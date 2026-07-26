"""核心模块：智能体基类."""

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from project_review.core.analyzer import ProjectMetadata
from project_review.core.prompts import build_project_context

logger = logging.getLogger(__name__)


@dataclass
class AgentResult:
    """单个智能体的分析结果."""

    agent_name: str
    agent_label: str
    overall_score: float
    grade: str
    summary: str
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)
    llm_powered: bool = False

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
            "llm_powered": self.llm_powered,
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
        ...

    def _make_result(
        self, score, summary, strengths=None, weaknesses=None, suggestions=None, details=None, llm_powered=False,
    ) -> AgentResult:
        return AgentResult(
            agent_name=self.name, agent_label=self.label,
            overall_score=min(max(score, 0), 100), grade=score_to_grade(score),
            summary=summary, strengths=strengths or [], weaknesses=weaknesses or [],
            suggestions=suggestions or [], details=details or {}, llm_powered=llm_powered,
        )


class LLMBaseAgent(BaseAgent):
    """支持 LLM 的智能体基类 —— 优先使用 LLM，失败时回退到规则分析."""

    system_prompt: str = ""

    def analyze(self, meta: ProjectMetadata) -> AgentResult:
        llm_result = self._analyze_with_llm(meta)
        if llm_result is not None:
            return llm_result
        logger.info("LLM unavailable for '%s', falling back to rule-based analysis.", self.name)
        return self._analyze_with_rules(meta)

    def _analyze_with_llm(self, meta: ProjectMetadata) -> AgentResult | None:
        from project_review.core.llm_client import get_llm_client
        client = get_llm_client()
        if not client.available:
            return None
        context = build_project_context(meta)
        user_message = f"请根据以下项目信息进行分析，并严格按照 JSON 格式输出结果。\n\n{context}"
        response = client.chat_json(messages=[{"role": "user", "content": user_message}], system_prompt=self.system_prompt)
        if response is None:
            logger.warning("LLM returned no valid JSON for '%s', falling back.", self.name)
            return None
        return self._parse_llm_response(response)

    def _parse_llm_response(self, response: dict[str, Any]) -> AgentResult:
        score = float(response.get("overall_score", 50))
        return AgentResult(
            agent_name=self.name, agent_label=self.label,
            overall_score=min(max(score, 0), 100), grade=score_to_grade(score),
            summary=response.get("summary", "LLM 分析完成"),
            strengths=response.get("strengths", []), weaknesses=response.get("weaknesses", []),
            suggestions=response.get("suggestions", []), details=response.get("details", {}),
            llm_powered=True,
        )

    def _analyze_with_rules(self, meta: ProjectMetadata) -> AgentResult:
        return self._make_result(score=50, summary="未实现规则分析，请覆盖 _analyze_with_rules()", weaknesses=["该智能体未实现规则分析逻辑"], suggestions=["请实现 _analyze_with_rules() 方法"], llm_powered=False)