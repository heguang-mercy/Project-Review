"""核心模块：多智能体调度器."""

import logging
from typing import Any

from project_review.core.agent import BaseAgent, AgentResult, score_to_grade
from project_review.core.analyzer import ProjectMetadata, analyze_project

logger = logging.getLogger(__name__)


class MultiAgentScheduler:
    """多智能体调度器：协调所有智能体进行项目审查."""

    def __init__(self, agents: list[BaseAgent] | None = None, enable_debate: bool = False):
        self._agents: list[BaseAgent] = agents or []
        self._enable_debate = enable_debate

    def register(self, agent: BaseAgent) -> None:
        self._agents.append(agent)

    def run(self, project_path: str) -> dict[str, Any]:
        from project_review.core.llm_client import llm_available as _llm_available
        llm_available = _llm_available()

        meta = analyze_project(project_path)

        results: list[AgentResult] = []
        for agent in self._agents:
            try:
                result = agent.analyze(meta)
                results.append(result)
            except Exception as e:
                logger.exception("Agent '%s' failed: %s", agent.name, e)
                results.append(AgentResult(
                    agent_name=agent.name, agent_label=agent.label,
                    overall_score=0, grade="D", summary=f"分析失败: {e}",
                ))

        debate_result = None
        debate_enabled = self._enable_debate and len(results) >= 2
        if debate_enabled:
            try:
                from project_review.core.debate import DebateProtocol
                protocol = DebateProtocol()
                debate_result = protocol.run(results)
                logger.info("辩论协议完成: %s", debate_result.get("protocol", "unknown"))
            except Exception as e:
                logger.warning("辩论协议失败，回退统计共识: %s", e)

        if debate_result and debate_result.get("protocol") == "debate":
            adjusted = debate_result.get("adjusted_results", [])
            if adjusted:
                composite_score = sum(a["adjusted_score"] for a in adjusted) / len(adjusted)
            else:
                composite_score = 0
        elif results:
            composite_score = sum(r.overall_score for r in results) / len(results)
        else:
            composite_score = 0

        return {
            "project": meta.to_dict(),
            "results": [r.to_dict() for r in results],
            "composite_score": round(composite_score, 1),
            "composite_grade": score_to_grade(composite_score),
            "debate_result": debate_result,
            "llm_available": llm_available,
            "debate_enabled": debate_enabled,
        }