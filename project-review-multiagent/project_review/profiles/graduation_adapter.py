"""专业毕设适配模块 —— 按学校层次、学位级别、专业三级定制.

支持:
- 5 个专业: CS, SE, AI, DS, Cybersec
- 3 个学校层次: 985, 211, 普通本科
- 3 个学位级别: 本科, 硕士, 博士

每个维度组合会产生不同的评分标准和期望值。
"""

from dataclasses import dataclass, field
from typing import Any

from project_review.core.analyzer import ProjectMetadata
from project_review.core.agent import AgentResult
from project_review.profiles import ProfileDef, DimensionDef, get_profile, BUILTIN_PROFILES
from project_review.profiles.evaluator import evaluate_with_profile


# ============================================================
# 学校层次与学位级别定义
# ============================================================

SCHOOL_LEVELS = {
    "985": {"name": "985高校", "difficulty": 1.0, "description": "要求最高，论文需有理论深度或创新点"},
    "211": {"name": "211高校", "difficulty": 0.85, "description": "要求较高，需有完整的系统和实验"},
    "general": {"name": "普通本科", "difficulty": 0.70, "description": "要求适中，侧重工程实践和完整性"},
}

DEGREE_LEVELS = {
    "bachelor": {
        "name": "本科",
        "description": "侧重知识综合运用和工程实践",
        "dimension_adjustments": {
            "research_depth": 0.8,      # 降低研究深度要求
            "innovation": 0.7,          # 降低创新要求
            "engineering": 1.2,         # 提高工程实践要求
            "implementation": 1.2,
            "workload": 1.0,
        },
        "grade_threshold_shift": 0,     # 分数阈值偏移
    },
    "master": {
        "name": "硕士",
        "description": "侧重研究能力和方法创新",
        "dimension_adjustments": {
            "research_depth": 1.3,      # 显著提高研究深度
            "innovation": 1.2,          # 提高创新要求
            "engineering": 1.0,
            "implementation": 1.0,
            "workload": 1.2,
        },
        "grade_threshold_shift": -5,    # 硕士评分更严格
    },
    "doctor": {
        "name": "博士",
        "description": "侧重理论创新和学术贡献",
        "dimension_adjustments": {
            "research_depth": 1.5,      # 最高研究深度
            "innovation": 1.4,          # 最高创新要求
            "engineering": 0.8,         # 降低工程权重
            "implementation": 0.8,
            "workload": 1.3,
        },
        "grade_threshold_shift": -10,   # 博士评分最严格
    },
}


# 专业 → 基础毕设场景映射
MAJOR_TO_PROFILE = {
    "cs": "graduation/cs_bachelor",
    "se": "graduation/se_bachelor",
    "ai": "graduation/ai_bachelor",
    "ds": "graduation/ds_bachelor",
    "cybersec": "graduation/cybersec_bachelor",
}

MAJOR_NAMES = {
    "cs": "计算机科学与技术",
    "se": "软件工程",
    "ai": "人工智能",
    "ds": "数据科学",
    "cybersec": "网络空间安全",
}


# ============================================================
# 毕设适配配置
# ============================================================

@dataclass
class GraduationConfig:
    """毕设评估配置."""
    major: str             # cs / se / ai / ds / cybersec
    school_level: str      # 985 / 211 / general
    degree_level: str      # bachelor / master / doctor

    @property
    def config_id(self) -> str:
        return f"graduation/{self.major}/{self.school_level}/{self.degree_level}"

    @property
    def display_name(self) -> str:
        school = SCHOOL_LEVELS[self.school_level]["name"]
        degree = DEGREE_LEVELS[self.degree_level]["name"]
        major = MAJOR_NAMES[self.major]
        return f"{major} {degree}毕设（{school}）"

    def build_profile(self) -> ProfileDef | None:
        """构建适配后的毕设评估 ProfileDef."""
        base_profile_id = MAJOR_TO_PROFILE.get(self.major)
        if base_profile_id is None:
            return None
        base = get_profile(base_profile_id)
        if base is None:
            return None

        school_cfg = SCHOOL_LEVELS[self.school_level]
        degree_cfg = DEGREE_LEVELS[self.degree_level]

        # 调整维度权重
        adjusted_dims: list[DimensionDef] = []
        for dim in base.dimensions:
            adj = degree_cfg["dimension_adjustments"]
            # 尝试匹配维度
            new_weight = dim.weight
            for pattern, multiplier in adj.items():
                if pattern in dim.key.lower() or pattern in dim.name:
                    new_weight = dim.weight * multiplier
                    break
            adjusted_dims.append(DimensionDef(
                name=dim.name, key=dim.key, weight=round(new_weight, 3),
                description=dim.description, scoring_rules=dim.scoring_rules,
            ))

        # 根据学校层次添加额外维度
        extra_dims: list[DimensionDef] = []
        if self.school_level == "985" and self.degree_level in ("master", "doctor"):
            extra_dims.append(DimensionDef(
                "学术创新", "academic_innovation", 0.15,
                "理论创新或方法创新程度",
            ))
        if self.degree_level in ("master", "doctor"):
            extra_dims.append(DimensionDef(
                "学术文献调研", "literature_review_depth", 0.10,
                "文献调研的广度和深度（含外文文献）",
            ))

        # 调整等级阈值
        shift = degree_cfg["grade_threshold_shift"]
        school_factor = school_cfg["difficulty"]
        adjusted_thresholds: dict[str, tuple[float, float]] = {}
        for grade, (lo, hi) in base.grade_thresholds.items():
            # 985硕博的S级门槛更高
            new_lo = lo + shift
            new_hi = hi + shift
            adjusted_thresholds[grade] = (max(0, new_lo), min(100, new_hi))

        # 学校层次相关加分规则
        school_bonuses: list[dict[str, Any]] = []
        if self.school_level == "985":
            school_bonuses.append(
                {"condition": "has_paper", "bonus": 5, "reason": "已有论文发表（985要求）"},
            )
        if self.degree_level == "doctor":
            school_bonuses.append(
                {"condition": "has_publication", "bonus": 8, "reason": "有学术论文发表"},
            )

        return ProfileDef(
            profile_id=self.config_id,
            name=self.display_name,
            description=f"{school_cfg['description']}；{degree_cfg['description']}",
            category="graduation",
            dimensions=adjusted_dims + extra_dims,
            grade_thresholds=adjusted_thresholds,
            tech_keywords=base.tech_keywords,
            bonus_rules=base.bonus_rules + school_bonuses,
            penalty_rules=base.penalty_rules,
        )


# ============================================================
# 内置适配配置
# ============================================================

ALL_GRAD_CONFIGS: dict[str, GraduationConfig] = {}


def _register_config(c: GraduationConfig) -> GraduationConfig:
    ALL_GRAD_CONFIGS[c.config_id] = c
    return c


# 为每个专业×学校×学位组合注册配置
for major in ["cs", "se", "ai", "ds", "cybersec"]:
    for school in ["985", "211", "general"]:
        for degree in ["bachelor", "master", "doctor"]:
            _register_config(GraduationConfig(
                major=major, school_level=school, degree_level=degree,
            ))


# ============================================================
# 公共 API
# ============================================================

def get_graduation_config(
    major: str,
    school_level: str = "general",
    degree_level: str = "bachelor",
) -> GraduationConfig | None:
    """获取毕设适配配置."""
    config_id = f"graduation/{major}/{school_level}/{degree_level}"
    return ALL_GRAD_CONFIGS.get(config_id)


def list_school_levels() -> list[dict[str, Any]]:
    """列出学校层次."""
    return [
        {"id": k, "name": v["name"], "description": v["description"]}
        for k, v in SCHOOL_LEVELS.items()
    ]


def list_degree_levels() -> list[dict[str, Any]]:
    """列出学位级别."""
    return [
        {"id": k, "name": v["name"], "description": v["description"]}
        for k, v in DEGREE_LEVELS.items()
    ]


def list_majors() -> list[dict[str, str]]:
    """列出支持的专业."""
    return [{"id": k, "name": v} for k, v in MAJOR_NAMES.items()]


def evaluate_graduation(
    meta: ProjectMetadata,
    agent_results: list[AgentResult],
    major: str = "cs",
    school_level: str = "general",
    degree_level: str = "bachelor",
) -> dict[str, Any]:
    """使用毕设适配配置进行评估."""
    config = get_graduation_config(major, school_level, degree_level)
    if config is None:
        return {"error": f"Unknown graduation config: {major}/{school_level}/{degree_level}"}

    profile = config.build_profile()
    if profile is None:
        return {"error": f"Unknown major: {major}"}

    # 临时注册
    BUILTIN_PROFILES[profile.profile_id] = profile
    result = evaluate_with_profile(meta, agent_results, profile.profile_id)
    del BUILTIN_PROFILES[profile.profile_id]

    # 添加配置元信息
    result["graduation_config"] = {
        "major": major,
        "major_name": MAJOR_NAMES.get(major, major),
        "school_level": school_level,
        "school_name": SCHOOL_LEVELS[school_level]["name"],
        "degree_level": degree_level,
        "degree_name": DEGREE_LEVELS[degree_level]["name"],
    }
    return result


def cross_evaluate_graduation(
    meta: ProjectMetadata,
    agent_results: list[AgentResult],
    major: str = "cs",
    degree_level: str = "bachelor",
) -> list[dict[str, Any]]:
    """跨学校层次评估同一项目，用于对比不同学校标准下的差异."""
    results = []
    for school_level in ["985", "211", "general"]:
        result = evaluate_graduation(meta, agent_results, major, school_level, degree_level)
        if "error" not in result:
            results.append(result)
    return results


def cross_evaluate_degree(
    meta: ProjectMetadata,
    agent_results: list[AgentResult],
    major: str = "cs",
    school_level: str = "general",
) -> list[dict[str, Any]]:
    """跨学位级别评估同一项目，用于对比不同学位标准下的差异."""
    results = []
    for degree_level in ["bachelor", "master", "doctor"]:
        result = evaluate_graduation(meta, agent_results, major, school_level, degree_level)
        if "error" not in result:
            results.append(result)
    return results