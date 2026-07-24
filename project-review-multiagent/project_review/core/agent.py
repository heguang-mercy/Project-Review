"""核心模块：智能体基类."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any
from project_review.core.analyzer import ProjectMetadata


@dataclass
class AgentResult:
    """单个智能体的分析结果."""

    agent_name: str
    agent_label: str  # 中文标签
    overall_score: float  # 0-100
    grade: str  # S/A/B/C/D
    summary: str  # 一句话总结
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "agent_name": self.agent_name,
            "agent_label": self.agent_label,
            "overall_score": self.overall_score,
            "grade": self.grade,
            "summary": self.summary,
            "strengths": self.strengths,
            "weaknesses": self.weaknesses,
            "suggestions": self.suggestions,
            "details": self.details,
        }


def score_to_grade(score: float) -> str:
    if score >= 90:
        return "S"
    if score >= 80:
        return "A"
    if score >= 65:
        return "B"
    if score >= 50:
        return "C"
    return "D"


class BaseAgent(ABC):
    """智能体基类."""

    name: str = "base"
    label: str = "基础智能体"

    @abstractmethod
    def analyze(self, meta: ProjectMetadata) -> AgentResult:
        """分析项目并返回结果."""
        ...

    def _make_result(
        self,
        score: float,
        summary: str,
        strengths: list[str] | None = None,
        weaknesses: list[str] | None = None,
        suggestions: list[str] | None = None,
        details: dict[str, Any] | None = None,
    ) -> AgentResult:
        return AgentResult(
            agent_name=self.name,
            agent_label=self.label,
            overall_score=min(max(score, 0), 100),
            grade=score_to_grade(score),
            summary=summary,
            strengths=strengths or [],
            weaknesses=weaknesses or [],
            suggestions=suggestions or [],
            details=details or {},
        )