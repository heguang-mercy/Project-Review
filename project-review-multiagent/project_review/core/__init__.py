"""核心模块."""

from project_review.core.agent import BaseAgent, LLMBaseAgent, AgentResult, score_to_grade
from project_review.core.analyzer import ProjectMetadata, FileInfo, analyze_project
from project_review.core.scheduler import MultiAgentScheduler
from project_review.core.debate import DebateProtocol
from project_review.core.llm_client import (
    LLMConfig,
    LLMClient,
    get_llm_client,
    llm_available,
    HAS_OPENAI,
)
from project_review.core.prompts import (
    build_project_context,
    CODE_QUALITY_SYSTEM,
    COMPETITION_SYSTEM,
    GITHUB_BRAND_SYSTEM,
    STAR_POTENTIAL_SYSTEM,
    GRADUATION_SYSTEM,
    CRITIC_SYSTEM,
    DEFENDER_SYSTEM,
    JUDGE_SYSTEM,
    SYNTHESIS_SYSTEM,
)
from project_review.core.language_utils import (
    LANGUAGE_MAP,
    IGNORED_DIRS,
    CODE_EXTENSIONS,
    detect_language,
    count_lines,
    estimate_complexity,
)
from project_review.core.scoring_utils import (
    normalize_score,
    weighted_average,
    confidence_interval,
    compute_improvement_potential,
    ensemble_score,
    compute_ranking,
)

__all__ = [
    "BaseAgent",
    "LLMBaseAgent",
    "AgentResult",
    "score_to_grade",
    "ProjectMetadata",
    "FileInfo",
    "analyze_project",
    "MultiAgentScheduler",
    "DebateProtocol",
    "LLMConfig",
    "LLMClient",
    "get_llm_client",
    "llm_available",
    "HAS_OPENAI",
    "build_project_context",
    "CODE_QUALITY_SYSTEM",
    "COMPETITION_SYSTEM",
    "GITHUB_BRAND_SYSTEM",
    "STAR_POTENTIAL_SYSTEM",
    "GRADUATION_SYSTEM",
    "CRITIC_SYSTEM",
    "DEFENDER_SYSTEM",
    "JUDGE_SYSTEM",
    "SYNTHESIS_SYSTEM",
    "LANGUAGE_MAP",
    "IGNORED_DIRS",
    "CODE_EXTENSIONS",
    "detect_language",
    "count_lines",
    "estimate_complexity",
    "normalize_score",
    "weighted_average",
    "confidence_interval",
    "compute_improvement_potential",
    "ensemble_score",
    "compute_ranking",
]