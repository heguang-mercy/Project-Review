"""评分配置文件系统 —— 多场景可配置评分模板."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class DimensionDef:
    """评分维度定义."""
    name: str
    key: str
    weight: float
    description: str = ""
    scoring_rules: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class ProfileDef:
    """评估场景配置文件."""
    profile_id: str
    name: str
    description: str
    category: str  # competition / graduation / github
    dimensions: list[DimensionDef] = field(default_factory=list)
    grade_thresholds: dict[str, tuple[float, float]] = field(default_factory=dict)
    tech_keywords: dict[str, list[str]] = field(default_factory=dict)
    bonus_rules: list[dict[str, Any]] = field(default_factory=list)
    penalty_rules: list[dict[str, Any]] = field(default_factory=list)

    def apply_weights(self, dimension_scores: dict[str, float]) -> float:
        """根据配置文件权重计算加权总分."""
        total = 0.0
        total_weight = 0.0
        for dim in self.dimensions:
            if dim.key in dimension_scores:
                total += dimension_scores[dim.key] * dim.weight
                total_weight += dim.weight
        if total_weight == 0:
            return 50.0
        return round(total / total_weight, 1)

    def to_grade(self, score: float) -> str:
        """根据配置文件阈值转换为等级."""
        for grade, (lo, hi) in sorted(self.grade_thresholds.items(),
                                       key=lambda x: -x[1][0]):
            if lo <= score <= hi:
                return grade
        # 超出最高阈值，返回最高等级
        max_grade = max(self.grade_thresholds.items(), key=lambda x: x[1][1])
        if score > max_grade[1][1]:
            return max_grade[0]
        return "D"


# ============================================================
# 内置场景配置
# ============================================================

BUILTIN_PROFILES: dict[str, ProfileDef] = {}


def _register(p: ProfileDef) -> ProfileDef:
    BUILTIN_PROFILES[p.profile_id] = p
    return p


# --- 竞赛场景 ---

_register(ProfileDef(
    profile_id="competition/computer_design",
    name="计算机设计大赛",
    description="中国大学生计算机设计大赛，侧重综合能力与创新性",
    category="competition",
    dimensions=[
        DimensionDef("技术创新性", "innovation", 0.30, "技术方案是否新颖、有独创性"),
        DimensionDef("工程完整性", "engineering", 0.20, "系统是否完整可运行，架构是否合理"),
        DimensionDef("应用价值", "practical_value", 0.20, "是否解决实际问题，有无社会价值"),
        DimensionDef("展示效果", "presentation", 0.15, "UI/UX 设计、演示效果、可视化"),
        DimensionDef("文档质量", "documentation", 0.15, "论文/报告/README 的完整性与规范性"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={
        "加分": ["AI", "机器学习", "深度学习", "大数据", "Web", "可视化", "创新"],
        "高权重": ["LLM", "transformer", "GPT", "diffusion", "多模态"],
    },
    bonus_rules=[
        {"condition": "has_web_ui", "bonus": 5, "reason": "有可视化界面，展示效果好"},
        {"condition": "has_demo_video", "bonus": 3, "reason": "有演示视频"},
    ],
    penalty_rules=[
        {"condition": "no_readme", "penalty": -10, "reason": "缺 README，评委无法快速了解项目"},
    ],
))

_register(ProfileDef(
    profile_id="competition/challenge_cup",
    name="挑战杯",
    description="挑战杯全国大学生课外学术科技作品竞赛，侧重学术创新与社会价值",
    category="competition",
    dimensions=[
        DimensionDef("学术创新性", "academic_innovation", 0.35, "理论创新、方法创新程度"),
        DimensionDef("社会价值", "social_value", 0.25, "对社会发展的贡献和实际应用前景"),
        DimensionDef("研究深度", "research_depth", 0.20, "理论分析、实验设计的科学性"),
        DimensionDef("工作量", "workload", 0.10, "研究工作的投入程度"),
        DimensionDef("规范性", "standardization", 0.10, "论文/报告格式、引用规范"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={
        "加分": ["论文", "专利", "实验", "理论", "算法", "模型", "创新"],
        "高权重": ["国家自然科学基金", "SCI", "顶会", "CCF"],
    },
))

_register(ProfileDef(
    profile_id="competition/internet_plus",
    name="互联网+",
    description="中国国际'互联网+'大学生创新创业大赛，侧重商业价值与落地能力",
    category="competition",
    dimensions=[
        DimensionDef("商业价值", "business_value", 0.30, "市场规模、商业模式可行性"),
        DimensionDef("技术创新", "tech_innovation", 0.25, "技术壁垒和竞争优势"),
        DimensionDef("团队能力", "team_capability", 0.15, "团队背景和执行能力"),
        DimensionDef("产品成熟度", "product_maturity", 0.15, "产品原型/ MVP 完成度"),
        DimensionDef("社会效益", "social_impact", 0.15, "带动就业、社会影响力"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={
        "加分": ["用户", "市场", "商业模式", "融资", "营收", "规模化"],
    },
))

_register(ProfileDef(
    profile_id="competition/acm",
    name="ACM/算法竞赛",
    description="ACM-ICPC、蓝桥杯等算法竞赛，侧重算法效率与代码质量",
    category="competition",
    dimensions=[
        DimensionDef("算法效率", "algorithm_efficiency", 0.40, "时间/空间复杂度优化"),
        DimensionDef("代码质量", "code_quality", 0.25, "代码规范、可读性"),
        DimensionDef("问题建模", "problem_modeling", 0.20, "将实际问题抽象为算法模型"),
        DimensionDef("实现完整性", "implementation", 0.15, "边界处理、鲁棒性"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={
        "加分": ["算法", "数据结构", "复杂度", "优化", "DP", "图论", "数论"],
    },
))

_register(ProfileDef(
    profile_id="competition/service_innovation",
    name="服创大赛",
    description="中国大学生服务外包创新创业大赛，侧重企业命题解决方案",
    category="competition",
    dimensions=[
        DimensionDef("需求理解", "requirement_understanding", 0.25, "对命题需求的分析深度"),
        DimensionDef("方案完整性", "solution_completeness", 0.25, "技术方案的完整度"),
        DimensionDef("工程质量", "engineering_quality", 0.20, "代码规范、架构设计"),
        DimensionDef("创新性", "innovation", 0.15, "方案的创新点和差异化"),
        DimensionDef("可落地性", "deployability", 0.15, "方案的实际可部署性"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
))

_register(ProfileDef(
    profile_id="competition/infosec",
    name="信息安全竞赛",
    description="全国大学生信息安全竞赛/CTF，侧重安全攻防能力",
    category="competition",
    dimensions=[
        DimensionDef("漏洞挖掘", "vulnerability_discovery", 0.30, "发现的漏洞数量和质量"),
        DimensionDef("攻击技术", "attack_technique", 0.25, "攻击手法的创新性和技术含量"),
        DimensionDef("防御方案", "defense_solution", 0.25, "防御策略的有效性"),
        DimensionDef("报告质量", "report_quality", 0.20, "漏洞报告的规范性"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={
        "加分": ["漏洞", "渗透", "逆向", "加密", "CTF", "SQL注入", "XSS", "缓冲区溢出"],
    },
))


# --- 毕设场景 ---

_register(ProfileDef(
    profile_id="graduation/cs_bachelor",
    name="计算机科学与技术（本科）",
    description="CS 本科毕设，侧重理论深度与算法设计",
    category="graduation",
    dimensions=[
        DimensionDef("算法与理论", "algorithm_theory", 0.30, "算法设计、复杂度分析、理论证明"),
        DimensionDef("系统实现", "system_implementation", 0.25, "系统完整性、代码质量"),
        DimensionDef("实验分析", "experiment_analysis", 0.15, "实验设计、数据对比、统计检验"),
        DimensionDef("文献综述", "literature_review", 0.10, "相关工作的覆盖度和理解深度"),
        DimensionDef("论文规范", "thesis_format", 0.10, "格式、引用、图表规范"),
        DimensionDef("工作量", "workload", 0.10, "代码量、实验量"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["算法", "复杂度", "证明", "数据结构", "理论"]},
))

_register(ProfileDef(
    profile_id="graduation/se_bachelor",
    name="软件工程（本科）",
    description="软件工程本科毕设，侧重工程实践与项目管理",
    category="graduation",
    dimensions=[
        DimensionDef("需求分析", "requirement_analysis", 0.20, "需求文档、用例分析"),
        DimensionDef("系统设计", "system_design", 0.25, "架构设计、UML 建模"),
        DimensionDef("编码实现", "implementation", 0.20, "代码质量、测试覆盖"),
        DimensionDef("测试与质量", "testing_quality", 0.15, "测试策略、缺陷管理"),
        DimensionDef("项目管理", "project_management", 0.10, "Git 工作流、CI/CD、文档"),
        DimensionDef("论文规范", "thesis_format", 0.10, "格式规范、图表质量"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["架构", "设计模式", "测试", "CI/CD", "敏捷", "DevOps"]},
))

_register(ProfileDef(
    profile_id="graduation/ai_bachelor",
    name="人工智能（本科）",
    description="AI 专业本科毕设，侧重模型创新与实验验证",
    category="graduation",
    dimensions=[
        DimensionDef("模型创新", "model_innovation", 0.30, "模型改进、新方法提出"),
        DimensionDef("实验验证", "experiment_validation", 0.25, "消融实验、对比实验、显著性检验"),
        DimensionDef("数据处理", "data_processing", 0.15, "数据采集、清洗、增强"),
        DimensionDef("工程实现", "engineering", 0.10, "模型部署、推理优化"),
        DimensionDef("文献综述", "literature_review", 0.10, "相关工作调研"),
        DimensionDef("论文规范", "thesis_format", 0.10, "格式与引用规范"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["深度学习", "神经网络", "transformer", "GPT", "LLM", "消融实验", "SOTA"]},
))

_register(ProfileDef(
    profile_id="graduation/ds_bachelor",
    name="数据科学（本科）",
    description="数据科学本科毕设，侧重数据分析与可视化",
    category="graduation",
    dimensions=[
        DimensionDef("数据分析", "data_analysis", 0.30, "分析方法的合理性和深度"),
        DimensionDef("可视化", "visualization", 0.20, "可视化效果和信息传达"),
        DimensionDef("模型应用", "model_application", 0.20, "模型选择与调优"),
        DimensionDef("数据工程", "data_engineering", 0.15, "数据处理流水线"),
        DimensionDef("业务洞察", "business_insight", 0.10, "从数据中提取的业务价值"),
        DimensionDef("论文规范", "thesis_format", 0.05, "格式规范"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["数据分析", "可视化", "pandas", "matplotlib", "SQL", "Spark"]},
))

_register(ProfileDef(
    profile_id="graduation/cybersec_bachelor",
    name="网络空间安全（本科）",
    description="网络安全本科毕设，侧重攻防技术与安全分析",
    category="graduation",
    dimensions=[
        DimensionDef("安全分析", "security_analysis", 0.30, "威胁建模、漏洞分析"),
        DimensionDef("攻防技术", "attack_defense", 0.25, "攻击/防御手法的技术含量"),
        DimensionDef("工具开发", "tool_development", 0.20, "安全工具的实用性"),
        DimensionDef("实验验证", "experiment", 0.15, "实验环境的真实性和可复现"),
        DimensionDef("论文规范", "thesis_format", 0.10, "格式规范"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["安全", "漏洞", "渗透", "加密", "CTF", "逆向", "恶意代码"]},
))


# --- GitHub 项目类型场景 ---

_register(ProfileDef(
    profile_id="github/framework",
    name="框架/库项目",
    description="开源框架或库，受众是开发者",
    category="github",
    dimensions=[
        DimensionDef("API设计", "api_design", 0.25, "API 的简洁性、一致性、易用性"),
        DimensionDef("文档质量", "documentation", 0.25, "API 文档、使用指南、示例代码"),
        DimensionDef("性能", "performance", 0.15, "性能基准、优化"),
        DimensionDef("社区运营", "community", 0.15, "Issue 响应、PR 合并、贡献指南"),
        DimensionDef("代码质量", "code_quality", 0.10, "测试覆盖、代码规范"),
        DimensionDef("生态兼容", "ecosystem", 0.10, "与主流框架的兼容性"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["API", "SDK", "library", "framework", "middleware", "plugin"]},
))

_register(ProfileDef(
    profile_id="github/dev_tool",
    name="开发者工具",
    description="CLI 工具、IDE 插件、DevOps 工具等",
    category="github",
    dimensions=[
        DimensionDef("解决痛点", "pain_point", 0.30, "是否解决了开发者的实际痛点"),
        DimensionDef("易用性", "usability", 0.25, "安装简单、上手快、文档清晰"),
        DimensionDef("效率提升", "efficiency", 0.20, "对开发效率的提升程度"),
        DimensionDef("跨平台", "cross_platform", 0.10, "多平台支持"),
        DimensionDef("社区活跃", "community", 0.15, "更新频率、Issue 处理"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["CLI", "tool", "devtools", "plugin", "extension", "automation"]},
))

_register(ProfileDef(
    profile_id="github/ai_application",
    name="AI 应用项目",
    description="基于 LLM/ML 的应用，受众广泛",
    category="github",
    dimensions=[
        DimensionDef("模型效果", "model_quality", 0.30, "模型/应用的效果和准确率"),
        DimensionDef("Demo体验", "demo_experience", 0.25, "在线 Demo、GIF 展示"),
        DimensionDef("新颖性", "novelty", 0.20, "创意的新颖程度"),
        DimensionDef("易用性", "usability", 0.15, "安装和使用门槛"),
        DimensionDef("可定制性", "customizability", 0.10, "是否支持自定义配置"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["GPT", "LLM", "AI", "ChatGPT", "langchain", "agent", "RAG"]},
))

_register(ProfileDef(
    profile_id="github/tutorial",
    name="教程/资源项目",
    description="Awesome 列表、教程、面试题等知识类项目",
    category="github",
    dimensions=[
        DimensionDef("内容质量", "content_quality", 0.35, "内容的准确性、深度、时效性"),
        DimensionDef("组织性", "organization", 0.25, "内容分类、目录结构、导航"),
        DimensionDef("覆盖面", "coverage", 0.20, "主题覆盖的广度"),
        DimensionDef("更新频率", "update_frequency", 0.10, "内容更新是否及时"),
        DimensionDef("社区贡献", "community_contrib", 0.10, "是否接受社区贡献"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["awesome", "tutorial", "guide", "handbook", "roadmap", "interview"]},
))

_register(ProfileDef(
    profile_id="github/research",
    name="研究论文代码",
    description="学术论文的官方实现代码",
    category="github",
    dimensions=[
        DimensionDef("可复现性", "reproducibility", 0.35, "实验是否可复现"),
        DimensionDef("代码质量", "code_quality", 0.25, "代码规范、注释"),
        DimensionDef("论文对应", "paper_correspondence", 0.20, "代码与论文的一致性"),
        DimensionDef("文档", "documentation", 0.10, "环境配置、运行说明"),
        DimensionDef("基准对比", "benchmark", 0.10, "是否提供基准测试结果"),
    ],
    grade_thresholds={"S": (90, 100), "A": (80, 89), "B": (65, 79), "C": (50, 64), "D": (0, 49)},
    tech_keywords={"加分": ["paper", "arxiv", "conference", "benchmark", "reproduce", "SOTA"]},
))


def get_profile(profile_id: str) -> ProfileDef | None:
    """获取内置场景配置."""
    return BUILTIN_PROFILES.get(profile_id)


def list_profiles(category: str | None = None) -> list[ProfileDef]:
    """列出所有场景配置，可按 category 过滤."""
    profiles = list(BUILTIN_PROFILES.values())
    if category:
        profiles = [p for p in profiles if p.category == category]
    return sorted(profiles, key=lambda p: p.profile_id)


def list_categories() -> list[str]:
    """列出所有场景类别."""
    cats = set(p.category for p in BUILTIN_PROFILES.values())
    return sorted(cats)


def register_profile(profile: ProfileDef) -> None:
    """动态注册一个场景配置."""
    BUILTIN_PROFILES[profile.profile_id] = profile


def unregister_profile(profile_id: str) -> None:
    """动态移除一个场景配置."""
    BUILTIN_PROFILES.pop(profile_id, None)