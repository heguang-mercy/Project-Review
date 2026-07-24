"""智能体模块."""

from project_review.agents.code_quality import CodeQualityAgent
from project_review.agents.competition import CompetitionAgent
from project_review.agents.github_brand import GitHubBrandAgent
from project_review.agents.star_potential import StarPotentialAgent
from project_review.agents.graduation import GraduationAgent

__all__ = [
    "CodeQualityAgent",
    "CompetitionAgent",
    "GitHubBrandAgent",
    "StarPotentialAgent",
    "GraduationAgent",
]

DEFAULT_AGENTS = [
    CodeQualityAgent(),
    CompetitionAgent(),
    GitHubBrandAgent(),
    StarPotentialAgent(),
    GraduationAgent(),
]