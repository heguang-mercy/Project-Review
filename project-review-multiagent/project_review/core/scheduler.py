"""核心模块：多智能体调度器."""

from typing import Any
from project_review.core.agent import BaseAgent, AgentResult
from project_review.core.analyzer import ProjectMetadata, analyze_project


class MultiAgentScheduler:
    """多智能体调度器：协调所有智能体进行项目审查."""

    def __init__(self, agents: list[BaseAgent] | None = None):
        self._agents: list[BaseAgent] = agents or []

    def register(self, agent: BaseAgent) -> None:
        self._agents.append(agent)

    def run(self, project_path: str) -> dict[str, Any]:
        """执行完整审查流程."""
        # 1. 分析项目结构
        meta = analyze_project(project_path)

        # 2. 各智能体并行分析
        results: list[AgentResult] = []
        for agent in self._agents:
            try:
                result = agent.analyze(meta)
                results.append(result)
            except Exception as e:
                results.append(AgentResult(
                    agent_name=agent.name,
                    agent_label=agent.label,
                    overall_score=0,
                    grade="D",
                    summary=f"分析失败: {e}",
                ))

        # 3. 计算综合评分
        if results:
            composite_score = sum(r.overall_score for r in results) / len(results)
        else:
            composite_score = 0

        return {
            "project": meta.to_dict(),
            "results": [r.to_dict() for r in results],
            "composite_score": round(composite_score, 1),
            "composite_grade": self._score_to_grade(composite_score),
        }

    @staticmethod
    def _score_to_grade(score: float) -> str:
        if score >= 90:
            return "S"
        if score >= 80:
            return "A"
        if score >= 65:
            return "B"
        if score >= 50:
            return "C"
        return "D"