"""辩论协议 —— 多智能体评审结果辩论机制."""

import logging
from typing import Any

from project_review.core.agent import AgentResult, score_to_grade
from project_review.core.prompts import CRITIC_SYSTEM, DEFENDER_SYSTEM, JUDGE_SYSTEM

logger = logging.getLogger(__name__)


class DebateProtocol:
    """多智能体辩论协议：通过 Critic → Defender → Judge 流程达成共识."""

    def __init__(self, max_rounds: int = 2):
        self._max_rounds = max_rounds

    def run(self, results: list[AgentResult]) -> dict[str, Any]:
        from project_review.core.llm_client import get_llm_client
        client = get_llm_client()
        if not client.available:
            return self._statistical_consensus(results)
        results_text = self._format_results_for_debate(results)
        critique = self._run_critic(client, results_text)
        if critique is None:
            return self._statistical_consensus(results)
        defense = self._run_defender(client, critique, results_text)
        if defense is None:
            return self._statistical_consensus(results)
        verdict = self._run_judge(client, critique, defense, results_text)
        if verdict is None:
            return self._statistical_consensus(results)
        return self._apply_verdict(results, verdict)

    def _run_critic(self, client, results_text):
        user_msg = f"以下是多个评审智能体对同一项目的分析结果，请找出其中存在的问题：\n\n{results_text}"
        return client.chat_json(messages=[{"role": "user", "content": user_msg}], system_prompt=CRITIC_SYSTEM)

    def _run_defender(self, client, critique, results_text):
        user_msg = (
            f"以下是原始评审结果：\n\n{results_text}\n\n"
            f"批评者质疑：目标智能体={critique.get('target_agent', '未知')}, "
            f"质疑点={critique.get('critique_points', [])}, "
            f"建议调整={critique.get('suggested_adjustment', {})}, "
            f"被忽略风险={critique.get('uncovered_risks', [])}\n\n请为被质疑的评审结果进行辩护。"
        )
        return client.chat_json(messages=[{"role": "user", "content": user_msg}], system_prompt=DEFENDER_SYSTEM)

    def _run_judge(self, client, critique, defense, results_text):
        user_msg = (
            f"原始评审结果：\n\n{results_text}\n\n"
            f"=== 批评者 ===\n质疑点：{critique.get('critique_points', [])}\n建议调整：{critique.get('suggested_adjustment', {})}\n\n"
            f"=== 辩护者 ===\n辩护点：{defense.get('defense_points', [])}\n承认：{defense.get('conceded_points', [])}\n建议修正：{defense.get('suggested_revision', {})}\n\n"
            f"请做出最终裁决。"
        )
        return client.chat_json(messages=[{"role": "user", "content": user_msg}], system_prompt=JUDGE_SYSTEM)

    def _apply_verdict(self, results, verdict):
        adjustments = verdict.get("agent_adjustments", {})
        adjusted_results = []
        for r in results:
            adj = adjustments.get(r.agent_name, {})
            adjusted_score = adj.get("adjusted_score", r.overall_score)
            adjusted_results.append({
                "agent_name": r.agent_name, "agent_label": r.agent_label,
                "original_score": r.overall_score, "adjusted_score": adjusted_score,
                "adjustment_reason": adj.get("adjustment_reason", "无调整"),
                "llm_powered": r.llm_powered,
            })
        final_scores = [a["adjusted_score"] for a in adjusted_results]
        composite = sum(final_scores) / len(final_scores) if final_scores else 0
        return {
            "protocol": "debate", "debate_rounds": 1,
            "verdict_summary": verdict.get("verdict_summary", "辩论完成"),
            "key_findings": verdict.get("key_findings", []),
            "debate_quality": verdict.get("debate_quality", "未知"),
            "adjusted_results": adjusted_results,
            "composite_score": round(composite, 1),
            "composite_grade": score_to_grade(composite),
        }

    @staticmethod
    def _format_results_for_debate(results):
        parts = []
        for i, r in enumerate(results, 1):
            parts.append(f"### 智能体 {i}: {r.agent_label} ({r.agent_name})")
            parts.append(f"- 评分: {r.overall_score:.1f}/100 (等级: {r.grade})")
            parts.append(f"- 总结: {r.summary}")
            if r.strengths:
                parts.append(f"- 优势: {', '.join(r.strengths[:5])}")
            if r.weaknesses:
                parts.append(f"- 不足: {', '.join(r.weaknesses[:5])}")
            if r.suggestions:
                parts.append(f"- 建议: {', '.join(r.suggestions[:5])}")
            parts.append("")
        return "\n".join(parts)

    @staticmethod
    def _statistical_consensus(results):
        if not results:
            return {"protocol": "statistical", "composite_score": 0, "composite_grade": "D", "adjusted_results": [], "key_findings": []}
        scores = [r.overall_score for r in results]
        composite = sum(scores) / len(scores)
        return {
            "protocol": "statistical",
            "composite_score": round(composite, 1),
            "composite_grade": score_to_grade(composite),
            "adjusted_results": [{"agent_name": r.agent_name, "agent_label": r.agent_label, "original_score": r.overall_score, "adjusted_score": r.overall_score, "adjustment_reason": "统计共识（辩论不可用）", "llm_powered": r.llm_powered} for r in results],
            "key_findings": ["辩论协议不可用，使用统计共识"],
        }