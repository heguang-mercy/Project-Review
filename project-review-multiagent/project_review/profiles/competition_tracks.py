"""竞赛矩阵模块 —— 6大赛事×多赛道定制化评估.

每项竞赛包含多个细分赛道，每个赛道有独立的评分维度、权重、
加分/扣分规则和技术关键词。赛道评估会继承基础竞赛配置，
并在此基础上进行赛道特化。
"""

from dataclasses import dataclass, field
from typing import Any

from project_review.core.analyzer import ProjectMetadata
from project_review.core.agent import AgentResult
from project_review.profiles import ProfileDef, DimensionDef, get_profile, BUILTIN_PROFILES


# ============================================================
# 竞赛赛道定义
# ============================================================

@dataclass
class CompetitionTrack:
    """竞赛赛道定义."""
    track_id: str
    name: str
    competition_id: str          # 所属竞赛，如 competition/computer_design
    description: str
    # 赛道特化维度（覆盖基础竞赛维度）
    dimension_overrides: dict[str, float] = field(default_factory=dict)  # key -> new_weight
    extra_dimensions: list[DimensionDef] = field(default_factory=list)    # 额外维度
    # 赛道特化规则
    bonus_rules: list[dict[str, Any]] = field(default_factory=list)
    penalty_rules: list[dict[str, Any]] = field(default_factory=list)
    tech_keywords: dict[str, list[str]] = field(default_factory=dict)
    # 赛道特化等级阈值（可选，不设置则继承基础竞赛）
    grade_thresholds: dict[str, tuple[float, float]] = field(default_factory=dict)

    def build_profile(self) -> ProfileDef:
        """基于基础竞赛配置 + 赛道特化，构建完整 ProfileDef."""
        base = get_profile(self.competition_id)
        if base is None:
            raise ValueError(f"Unknown competition: {self.competition_id}")

        # 合并维度：基础维度 + 权重覆盖 + 额外维度
        base_dims = {d.key: d for d in base.dimensions}
        merged_dims: list[DimensionDef] = []
        for d in base.dimensions:
            new_weight = self.dimension_overrides.get(d.key, d.weight)
            merged_dims.append(DimensionDef(
                name=d.name, key=d.key, weight=new_weight,
                description=d.description, scoring_rules=d.scoring_rules,
            ))
        merged_dims.extend(self.extra_dimensions)

        # 合并规则
        merged_bonus = base.bonus_rules + self.bonus_rules
        merged_penalty = base.penalty_rules + self.penalty_rules

        # 合并关键词
        merged_keywords: dict[str, list[str]] = {}
        for cat, kws in base.tech_keywords.items():
            merged_keywords[cat] = list(kws)
        for cat, kws in self.tech_keywords.items():
            if cat in merged_keywords:
                merged_keywords[cat].extend(kws)
            else:
                merged_keywords[cat] = list(kws)

        # 阈值
        thresholds = self.grade_thresholds if self.grade_thresholds else base.grade_thresholds

        return ProfileDef(
            profile_id=self.track_id,
            name=f"{base.name} - {self.name}",
            description=self.description,
            category="competition",
            dimensions=merged_dims,
            grade_thresholds=thresholds,
            tech_keywords=merged_keywords,
            bonus_rules=merged_bonus,
            penalty_rules=merged_penalty,
        )


# ============================================================
# 全部赛道注册表
# ============================================================

ALL_TRACKS: dict[str, CompetitionTrack] = {}


def _register_track(t: CompetitionTrack) -> CompetitionTrack:
    ALL_TRACKS[t.track_id] = t
    return t


# ============================================================
# 1. 计算机设计大赛 — 7 个赛道
# ============================================================

_register_track(CompetitionTrack(
    track_id="competition/computer_design/ai",
    name="人工智能应用赛道",
    competition_id="competition/computer_design",
    description="计算机设计大赛-人工智能应用赛道，侧重 AI 模型创新与落地效果",
    dimension_overrides={
        "innovation": 0.35,       # AI 赛道更看重创新
        "engineering": 0.15,      # 降低工程权重
        "practical_value": 0.20,
        "presentation": 0.15,
        "documentation": 0.15,
    },
    extra_dimensions=[
        DimensionDef("模型效果", "model_effectiveness", 0.15,
                     "模型准确率、推理速度等指标"),
        DimensionDef("数据质量", "data_quality", 0.10,
                     "数据集规模、标注质量、数据增强"),
    ],
    tech_keywords={
        "加分": ["深度学习", "神经网络", "transformer", "GPT", "LLM", "langchain",
                 "agent", "RAG", "fine-tuning", "embedding", "向量数据库"],
        "高权重": ["SOTA", "顶会", "论文", "消融实验", "对比实验"],
    },
    bonus_rules=[
        {"condition": "has_model_weights", "bonus": 5, "reason": "提供预训练模型权重"},
        {"condition": "has_benchmark", "bonus": 5, "reason": "有基准测试对比"},
    ],
    penalty_rules=[
        {"condition": "no_dataset_doc", "penalty": -5, "reason": "缺少数据集说明"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/computer_design/software",
    name="软件应用与开发赛道",
    competition_id="competition/computer_design",
    description="计算机设计大赛-软件应用与开发赛道，侧重工程实践与用户体验",
    dimension_overrides={
        "innovation": 0.20,
        "engineering": 0.30,      # 软件赛道更看重工程
        "practical_value": 0.25,
        "presentation": 0.15,
        "documentation": 0.10,
    },
    extra_dimensions=[
        DimensionDef("用户体验", "user_experience", 0.15,
                     "UI/UX 设计质量、交互流畅度"),
        DimensionDef("测试覆盖", "test_coverage", 0.10,
                     "单元测试、集成测试覆盖率"),
    ],
    tech_keywords={
        "加分": ["微服务", "RESTful", "GraphQL", "WebSocket", "Docker", "K8s",
                 "Spring", "Django", "React", "Vue", "Next.js", "全栈"],
        "高权重": ["高并发", "分布式", "缓存", "消息队列", "CI/CD"],
    },
    bonus_rules=[
        {"condition": "has_docker", "bonus": 5, "reason": "提供 Docker 容器化部署"},
        {"condition": "has_api_doc", "bonus": 3, "reason": "有 API 文档"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/computer_design/iot",
    name="物联网应用赛道",
    competition_id="competition/computer_design",
    description="计算机设计大赛-物联网应用赛道，侧重软硬件结合与系统集成",
    dimension_overrides={
        "innovation": 0.25,
        "engineering": 0.25,
        "practical_value": 0.25,
        "presentation": 0.15,
        "documentation": 0.10,
    },
    extra_dimensions=[
        DimensionDef("硬件集成", "hardware_integration", 0.15,
                     "传感器、嵌入式设备等硬件集成度"),
        DimensionDef("实时性", "real_time_performance", 0.10,
                     "系统响应延迟、实时数据处理"),
    ],
    tech_keywords={
        "加分": ["IoT", "物联网", "传感器", "嵌入式", "Arduino", "树莓派",
                 "MQTT", "边缘计算", "低功耗", "ZigBee", "LoRa"],
        "高权重": ["实时", "硬件", "STM32", "ESP32", "智能家居"],
    },
    bonus_rules=[
        {"condition": "has_hardware_design", "bonus": 5, "reason": "有硬件设计图/电路图"},
        {"condition": "has_demo_video", "bonus": 5, "reason": "有实物演示视频"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/computer_design/bigdata",
    name="大数据应用赛道",
    competition_id="competition/computer_design",
    description="计算机设计大赛-大数据应用赛道，侧重数据处理与可视化分析",
    dimension_overrides={
        "innovation": 0.25,
        "engineering": 0.20,
        "practical_value": 0.25,
        "presentation": 0.15,
        "documentation": 0.15,
    },
    extra_dimensions=[
        DimensionDef("数据规模", "data_scale", 0.15,
                     "处理的数据量级、数据源多样性"),
        DimensionDef("可视化效果", "visualization_quality", 0.15,
                     "可视化图表的美观性和信息传达力"),
    ],
    tech_keywords={
        "加分": ["大数据", "Spark", "Hadoop", "Flink", "Kafka", "数据仓库",
                 "数据湖", "数据挖掘", "数据清洗", "数据可视化", "dashboard"],
        "高权重": ["TB级", "实时流", "批处理", "OLAP", "数据治理"],
    },
    bonus_rules=[
        {"condition": "has_dashboard", "bonus": 5, "reason": "有数据可视化仪表盘"},
        {"condition": "has_data_pipeline", "bonus": 5, "reason": "有完整数据流水线"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/computer_design/visualization",
    name="信息可视化设计赛道",
    competition_id="competition/computer_design",
    description="计算机设计大赛-信息可视化设计赛道，侧重视觉设计与信息传达",
    dimension_overrides={
        "innovation": 0.25,
        "engineering": 0.15,
        "practical_value": 0.20,
        "presentation": 0.30,     # 可视化赛道展示权重最高
        "documentation": 0.10,
    },
    extra_dimensions=[
        DimensionDef("视觉设计", "visual_design", 0.25,
                     "色彩搭配、布局、动画效果"),
        DimensionDef("交互体验", "interaction", 0.15,
                     "用户交互的流畅性和直观性"),
    ],
    tech_keywords={
        "加分": ["可视化", "D3.js", "ECharts", "Three.js", "WebGL", "canvas",
                 "信息图", "数据故事", "交互式", "动画", "SVG", "地图"],
        "高权重": ["设计", "美学", "用户体验", "响应式", "故事叙述"],
    },
    bonus_rules=[
        {"condition": "has_interactive_demo", "bonus": 5, "reason": "有交互式演示"},
        {"condition": "has_design_doc", "bonus": 3, "reason": "有设计文档"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/computer_design/digital_media",
    name="数字媒体与游戏设计赛道",
    competition_id="competition/computer_design",
    description="计算机设计大赛-数字媒体与游戏设计赛道，侧重创意与技术融合",
    dimension_overrides={
        "innovation": 0.30,
        "engineering": 0.15,
        "practical_value": 0.15,
        "presentation": 0.30,
        "documentation": 0.10,
    },
    extra_dimensions=[
        DimensionDef("创意表现", "creativity", 0.25,
                     "创意构思的新颖性和艺术表现力"),
        DimensionDef("技术实现", "tech_realization", 0.15,
                     "渲染、物理引擎等技术实现质量"),
    ],
    tech_keywords={
        "加分": ["Unity", "Unreal", "游戏", "动画", "VR", "AR", "3D",
                 "渲染", "shader", "粒子", "音效", "交互叙事"],
        "高权重": ["创意", "沉浸式", "游戏引擎", "实时渲染", "体感"],
    },
    bonus_rules=[
        {"condition": "has_demo_video", "bonus": 5, "reason": "有游戏/动画演示视频"},
        {"condition": "has_playable_build", "bonus": 5, "reason": "有可运行版本"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/computer_design/microclass",
    name="微课与教学辅助赛道",
    competition_id="competition/computer_design",
    description="计算机设计大赛-微课与教学辅助赛道，侧重教学设计和技术应用",
    dimension_overrides={
        "innovation": 0.25,
        "engineering": 0.15,
        "practical_value": 0.25,
        "presentation": 0.20,
        "documentation": 0.15,
    },
    extra_dimensions=[
        DimensionDef("教学效果", "teaching_effectiveness", 0.20,
                     "知识传递的清晰度和学习效果"),
        DimensionDef("内容设计", "content_design", 0.15,
                     "课程内容的系统性和层次性"),
    ],
    tech_keywords={
        "加分": ["教育", "教学", "微课", "在线学习", "互动", "评测",
                 "课件", "视频", "题库", "自适应学习"],
        "高权重": ["教学设计", "学习效果", "知识图谱", "个性化"],
    },
    bonus_rules=[
        {"condition": "has_lesson_plan", "bonus": 3, "reason": "有教案/教学设计文档"},
        {"condition": "has_demo_video", "bonus": 5, "reason": "有教学演示视频"},
    ],
))


# ============================================================
# 2. 挑战杯 — 4 个赛道
# ============================================================

_register_track(CompetitionTrack(
    track_id="competition/challenge_cup/natural_science",
    name="自然科学类学术论文",
    competition_id="competition/challenge_cup",
    description="挑战杯-自然科学类，侧重学术论文的理论深度与实验严谨性",
    dimension_overrides={
        "academic_innovation": 0.35,
        "social_value": 0.15,
        "research_depth": 0.30,
        "workload": 0.10,
        "standardization": 0.10,
    },
    extra_dimensions=[
        DimensionDef("论文质量", "paper_quality", 0.15,
                     "论文结构、论证逻辑、语言表达"),
        DimensionDef("实验可复现", "reproducibility", 0.10,
                     "实验是否可复现、数据是否公开"),
    ],
    tech_keywords={
        "加分": ["论文", "SCI", "EI", "CCF", "会议", "期刊", "理论证明",
                 "定理", "引理", "实验", "数据集", "开源"],
        "高权重": ["顶会", "顶刊", "transformer", "注意力机制", "SOTA"],
    },
    bonus_rules=[
        {"condition": "has_paper", "bonus": 8, "reason": "已有论文产出"},
        {"condition": "has_open_data", "bonus": 5, "reason": "数据集开源"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/challenge_cup/tech_invention_a",
    name="科技发明制作A类",
    competition_id="competition/challenge_cup",
    description="挑战杯-科技发明A类（高技术、高投入），侧重技术含量与创新程度",
    dimension_overrides={
        "academic_innovation": 0.30,
        "social_value": 0.20,
        "research_depth": 0.25,
        "workload": 0.15,
        "standardization": 0.10,
    },
    extra_dimensions=[
        DimensionDef("技术壁垒", "tech_barrier", 0.15,
                     "技术门槛和不可替代性"),
        DimensionDef("产业化前景", "industrialization", 0.10,
                     "技术成果转化的可行性"),
    ],
    tech_keywords={
        "加分": ["专利", "原型", "样机", "芯片", "新材料", "生物", "量子",
                 "卫星", "航空航天", "机器人", "智能制造"],
        "高权重": ["发明专利", "产业化", "核心技术", "自主可控", "卡脖子"],
    },
    bonus_rules=[
        {"condition": "has_patent", "bonus": 10, "reason": "有专利/专利申请"},
        {"condition": "has_prototype", "bonus": 8, "reason": "有实物原型/样机"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/challenge_cup/tech_invention_b",
    name="科技发明制作B类",
    competition_id="competition/challenge_cup",
    description="挑战杯-科技发明B类（小发明、小制作），侧重实用性与创新性",
    dimension_overrides={
        "academic_innovation": 0.25,
        "social_value": 0.25,
        "research_depth": 0.20,
        "workload": 0.15,
        "standardization": 0.15,
    },
    extra_dimensions=[
        DimensionDef("实用价值", "utility", 0.15,
                     "解决实际问题的有效性"),
        DimensionDef("成本效益", "cost_effectiveness", 0.10,
                     "制作成本与效益比"),
    ],
    tech_keywords={
        "加分": ["实用", "便捷", "改进", "优化", "自动化", "智能",
                 "传感器", "单片机", "3D打印", "DIY", "开源硬件"],
        "高权重": ["实用型", "低成本", "可推广", "便民"],
    },
    bonus_rules=[
        {"condition": "has_prototype", "bonus": 5, "reason": "有实物原型"},
        {"condition": "has_user_test", "bonus": 3, "reason": "有用户测试反馈"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/challenge_cup/social_science",
    name="哲学社会科学类",
    competition_id="competition/challenge_cup",
    description="挑战杯-哲学社会科学类（含社会调查与报告），侧重社会调研与政策建议",
    dimension_overrides={
        "academic_innovation": 0.25,
        "social_value": 0.35,
        "research_depth": 0.20,
        "workload": 0.10,
        "standardization": 0.10,
    },
    extra_dimensions=[
        DimensionDef("调研方法", "survey_methodology", 0.15,
                     "调研方法的科学性和样本代表性"),
        DimensionDef("政策价值", "policy_value", 0.15,
                     "研究成果的政策参考价值"),
    ],
    tech_keywords={
        "加分": ["调研", "问卷", "访谈", "案例分析", "统计分析",
                 "政策建议", "社会治理", "民生", "大数据分析"],
        "高权重": ["实证研究", "社会调查", "政策", "公共管理"],
    },
    bonus_rules=[
        {"condition": "has_survey_data", "bonus": 5, "reason": "有调研原始数据"},
        {"condition": "has_policy_brief", "bonus": 5, "reason": "有政策建议报告"},
    ],
))


# ============================================================
# 3. 互联网+ — 3 个赛道
# ============================================================

_register_track(CompetitionTrack(
    track_id="competition/internet_plus/main",
    name="高教主赛道",
    competition_id="competition/internet_plus",
    description="互联网+-高教主赛道（创意组/初创组/成长组），侧重商业创新与市场潜力",
    dimension_overrides={
        "business_value": 0.30,
        "tech_innovation": 0.25,
        "team_capability": 0.15,
        "product_maturity": 0.15,
        "social_impact": 0.15,
    },
    extra_dimensions=[
        DimensionDef("商业模式", "business_model", 0.15,
                     "商业模式的清晰度和可行性"),
        DimensionDef("竞争壁垒", "competitive_moat", 0.10,
                     "技术、数据、网络效应等竞争壁垒"),
    ],
    tech_keywords={
        "加分": ["商业模式", "市场", "用户增长", "营收", "融资", "估值",
                 "MVP", "PMF", "规模化", "SaaS", "平台"],
        "高权重": ["独角兽", "IPO", "A轮", "B轮", "ARR", "MRR"],
    },
    bonus_rules=[
        {"condition": "has_business_plan", "bonus": 5, "reason": "有商业计划书"},
        {"condition": "has_user_data", "bonus": 5, "reason": "有用户数据/市场验证"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/internet_plus/red_dream",
    name="青年红色筑梦之旅赛道",
    competition_id="competition/internet_plus",
    description="互联网+-红旅赛道（公益组/商业组），侧重社会价值与乡村振兴",
    dimension_overrides={
        "business_value": 0.20,
        "tech_innovation": 0.20,
        "team_capability": 0.15,
        "product_maturity": 0.15,
        "social_impact": 0.30,     # 红旅赛道社会价值权重最高
    },
    extra_dimensions=[
        DimensionDef("乡村振兴", "rural_revitalization", 0.15,
                     "对乡村振兴的实际贡献"),
        DimensionDef("可持续性", "sustainability", 0.10,
                     "项目长期运营的可持续性"),
    ],
    tech_keywords={
        "加分": ["乡村振兴", "扶贫", "公益", "农村", "农业", "教育公平",
                 "医疗", "环保", "碳中和", "非遗", "助农", "电商"],
        "高权重": ["社会企业", "影响力", "可持续", "公益"],
    },
    bonus_rules=[
        {"condition": "has_impact_report", "bonus": 5, "reason": "有社会影响力报告"},
        {"condition": "has_field_research", "bonus": 5, "reason": "有实地调研记录"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/internet_plus/vocational",
    name="职教赛道",
    competition_id="competition/internet_plus",
    description="互联网+-职教赛道，侧重技术技能与创新创业结合",
    dimension_overrides={
        "business_value": 0.25,
        "tech_innovation": 0.20,
        "team_capability": 0.20,
        "product_maturity": 0.20,
        "social_impact": 0.15,
    },
    extra_dimensions=[
        DimensionDef("技能应用", "skill_application", 0.15,
                     "专业技能的实际应用水平"),
        DimensionDef("可操作性", "operability", 0.10,
                     "项目落地的实操性"),
    ],
    tech_keywords={
        "加分": ["技能", "实操", "产教融合", "校企合作", "工作室",
                 "工匠", "技改", "工艺", "流程优化", "降本增效"],
        "高权重": ["技能大赛", "职业资格", "产教", "实训"],
    },
    bonus_rules=[
        {"condition": "has_skill_cert", "bonus": 3, "reason": "有技能认证/资格证书"},
        {"condition": "has_enterprise_coop", "bonus": 5, "reason": "有企业合作证明"},
    ],
))


# ============================================================
# 4. ACM/算法竞赛 — 2 个赛道
# ============================================================

_register_track(CompetitionTrack(
    track_id="competition/acm/algorithm",
    name="算法设计赛道",
    competition_id="competition/acm",
    description="ACM/算法竞赛-算法设计赛道，侧重算法创新与理论分析",
    dimension_overrides={
        "algorithm_efficiency": 0.35,
        "code_quality": 0.20,
        "problem_modeling": 0.25,
        "implementation": 0.20,
    },
    extra_dimensions=[
        DimensionDef("算法创新", "algorithm_innovation", 0.15,
                     "算法设计的创新性和巧妙性"),
        DimensionDef("复杂度分析", "complexity_analysis", 0.10,
                     "时间/空间复杂度的严格分析"),
    ],
    tech_keywords={
        "加分": ["算法", "数据结构", "复杂度", "DP", "动态规划", "贪心",
                 "图论", "数论", "字符串", "计算几何", "概率", "随机化"],
        "高权重": ["O(log n)", "O(n)", "近似算法", "NP", "多项式"],
    },
    bonus_rules=[
        {"condition": "has_complexity_proof", "bonus": 5, "reason": "有复杂度分析证明"},
        {"condition": "has_benchmark", "bonus": 5, "reason": "有性能基准测试"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/acm/programming",
    name="程序设计赛道",
    competition_id="competition/acm",
    description="ACM/算法竞赛-程序设计赛道，侧重工程实现与代码质量",
    dimension_overrides={
        "algorithm_efficiency": 0.25,
        "code_quality": 0.35,
        "problem_modeling": 0.20,
        "implementation": 0.20,
    },
    extra_dimensions=[
        DimensionDef("工程规范", "engineering_standards", 0.15,
                     "代码风格、命名规范、模块化"),
        DimensionDef("鲁棒性", "robustness", 0.10,
                     "边界处理、异常处理、输入验证"),
    ],
    tech_keywords={
        "加分": ["代码规范", "单元测试", "异常处理", "日志", "调试",
                 "重构", "设计模式", "clean code", "SOLID", "代码审查"],
        "高权重": ["生产级", "健壮", "可维护", "可扩展"],
    },
    bonus_rules=[
        {"condition": "has_tests", "bonus": 5, "reason": "有完善的单元测试"},
        {"condition": "has_ci", "bonus": 5, "reason": "有 CI/CD 流水线"},
    ],
))


# ============================================================
# 5. 服创大赛 — 3 个赛道
# ============================================================

_register_track(CompetitionTrack(
    track_id="competition/service_innovation/enterprise",
    name="企业命题类",
    competition_id="competition/service_innovation",
    description="服创大赛-企业命题类，侧重企业真实需求的理解与解决方案",
    dimension_overrides={
        "requirement_understanding": 0.30,
        "solution_completeness": 0.25,
        "engineering_quality": 0.20,
        "innovation": 0.10,
        "deployability": 0.15,
    },
    extra_dimensions=[
        DimensionDef("企业反馈", "enterprise_feedback", 0.10,
                     "企业导师的反馈评价"),
        DimensionDef("交付质量", "delivery_quality", 0.10,
                     "项目交付的完整度和专业度"),
    ],
    tech_keywords={
        "加分": ["企业", "命题", "需求分析", "解决方案", "交付", "外包",
                 "协作", "客户", "验收", "SLA", "项目管理"],
        "高权重": ["企业级", "生产环境", "交付", "验收标准"],
    },
    bonus_rules=[
        {"condition": "has_requirement_doc", "bonus": 5, "reason": "有需求分析文档"},
        {"condition": "has_acceptance_report", "bonus": 5, "reason": "有验收报告"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/service_innovation/entrepreneurship",
    name="创业实践类",
    competition_id="competition/service_innovation",
    description="服创大赛-创业实践类，侧重创业项目的可行性与市场验证",
    dimension_overrides={
        "requirement_understanding": 0.15,
        "solution_completeness": 0.25,
        "engineering_quality": 0.20,
        "innovation": 0.25,
        "deployability": 0.15,
    },
    extra_dimensions=[
        DimensionDef("市场验证", "market_validation", 0.15,
                     "是否有用户使用、付费等市场验证"),
        DimensionDef("团队执行", "team_execution", 0.10,
                     "团队的执行力和过往成果"),
    ],
    tech_keywords={
        "加分": ["创业", "市场", "用户", "营收", "产品", "运营",
                 "增长", "留存", "转化", "变现", "融资"],
        "高权重": ["PMF", "MVP", "用户增长", "付费用户"],
    },
    bonus_rules=[
        {"condition": "has_user_data", "bonus": 5, "reason": "有真实用户数据"},
        {"condition": "has_revenue", "bonus": 8, "reason": "有营收记录"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/service_innovation/wuxi",
    name="创响无锡类",
    competition_id="competition/service_innovation",
    description="服创大赛-创响无锡类，侧重无锡本地产业结合与落地",
    dimension_overrides={
        "requirement_understanding": 0.20,
        "solution_completeness": 0.25,
        "engineering_quality": 0.20,
        "innovation": 0.15,
        "deployability": 0.20,
    },
    extra_dimensions=[
        DimensionDef("产业契合", "industry_fit", 0.15,
                     "与无锡当地产业的契合度"),
        DimensionDef("落地可行性", "local_feasibility", 0.10,
                     "在本地落地的实际可行性"),
    ],
    tech_keywords={
        "加分": ["无锡", "物联网", "智能制造", "集成电路", "生物医药",
                 "新能源", "本地化", "产业升级", "数字化转型"],
        "高权重": ["产业落地", "本地化", "产业链"],
    },
    bonus_rules=[
        {"condition": "has_local_partner", "bonus": 5, "reason": "有本地合作伙伴"},
        {"condition": "has_deployment_plan", "bonus": 5, "reason": "有本地部署计划"},
    ],
))


# ============================================================
# 6. 信息安全竞赛 — 3 个赛道
# ============================================================

_register_track(CompetitionTrack(
    track_id="competition/infosec/works",
    name="作品赛",
    competition_id="competition/infosec",
    description="信安竞赛-作品赛，侧重安全产品的创新性与实用性",
    dimension_overrides={
        "vulnerability_discovery": 0.25,
        "attack_technique": 0.20,
        "defense_solution": 0.30,
        "report_quality": 0.25,
    },
    extra_dimensions=[
        DimensionDef("安全效果", "security_effectiveness", 0.15,
                     "安全防护/检测的实际效果"),
        DimensionDef("实用性", "practicality", 0.10,
                     "安全工具的易用性和实用性"),
    ],
    tech_keywords={
        "加分": ["安全产品", "防火墙", "IDS", "IPS", "WAF", "SIEM",
                 "威胁检测", "入侵检测", "态势感知", "零信任", "安全运营"],
        "高权重": ["产品化", "企业级", "安全架构", "合规"],
    },
    bonus_rules=[
        {"condition": "has_security_test", "bonus": 5, "reason": "有安全测试报告"},
        {"condition": "has_deployment_guide", "bonus": 3, "reason": "有部署指南"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/infosec/ctf",
    name="创新实践能力赛(CTF)",
    competition_id="competition/infosec",
    description="信安竞赛-CTF赛道，侧重实战攻防能力",
    dimension_overrides={
        "vulnerability_discovery": 0.30,
        "attack_technique": 0.30,
        "defense_solution": 0.20,
        "report_quality": 0.20,
    },
    extra_dimensions=[
        DimensionDef("解题能力", "problem_solving", 0.15,
                     "CTF 题目解题的思路和技巧"),
        DimensionDef("自动化程度", "automation", 0.10,
                     "自动化工具的开发水平"),
    ],
    tech_keywords={
        "加分": ["CTF", "Web安全", "Pwn", "Reverse", "Crypto", "Misc",
                 "二进制", "逆向工程", "密码学", "ROP", "shellcode", "栈溢出"],
        "高权重": ["0day", "exploit", "payload", "提权", "内网渗透"],
    },
    bonus_rules=[
        {"condition": "has_ctf_writeup", "bonus": 5, "reason": "有 CTF Writeup"},
        {"condition": "has_automation_tool", "bonus": 5, "reason": "有自动化工具"},
    ],
))

_register_track(CompetitionTrack(
    track_id="competition/infosec/network_security",
    name="网络攻防赛道",
    competition_id="competition/infosec",
    description="信安竞赛-网络攻防赛道，侧重网络层面的安全攻防",
    dimension_overrides={
        "vulnerability_discovery": 0.25,
        "attack_technique": 0.25,
        "defense_solution": 0.25,
        "report_quality": 0.25,
    },
    extra_dimensions=[
        DimensionDef("网络分析", "network_analysis", 0.15,
                     "网络流量分析、协议分析能力"),
        DimensionDef("应急响应", "incident_response", 0.10,
                     "安全事件的应急响应能力"),
    ],
    tech_keywords={
        "加分": ["网络", "流量", "抓包", "Wireshark", "nmap", "metasploit",
                 "DDoS", "DNS", "SSL/TLS", "VPN", "代理", "隧道"],
        "高权重": ["APT", "威胁情报", "蜜罐", "IDS", "防火墙"],
    },
    bonus_rules=[
        {"condition": "has_network_topo", "bonus": 3, "reason": "有网络拓扑图"},
        {"condition": "has_incident_report", "bonus": 5, "reason": "有应急响应报告"},
    ],
))


# ============================================================
# 公共 API
# ============================================================

def get_track(track_id: str) -> CompetitionTrack | None:
    """获取赛道定义."""
    return ALL_TRACKS.get(track_id)


def list_tracks(competition_id: str | None = None) -> list[CompetitionTrack]:
    """列出赛道，可按竞赛筛选."""
    tracks = list(ALL_TRACKS.values())
    if competition_id:
        tracks = [t for t in tracks if t.competition_id == competition_id]
    return sorted(tracks, key=lambda t: t.track_id)


def get_competition_track_map() -> dict[str, list[CompetitionTrack]]:
    """获取竞赛 -> 赛道列表的映射."""
    result: dict[str, list[CompetitionTrack]] = {}
    for t in ALL_TRACKS.values():
        if t.competition_id not in result:
            result[t.competition_id] = []
        result[t.competition_id].append(t)
    return result


def build_track_profile(track_id: str) -> ProfileDef | None:
    """构建赛道的完整 ProfileDef（含基础竞赛配置继承）."""
    track = get_track(track_id)
    if track is None:
        return None
    return track.build_profile()


def evaluate_with_track(
    meta: ProjectMetadata,
    agent_results: list[AgentResult],
    track_id: str,
) -> dict[str, Any]:
    """使用赛道配置进行评估."""
    from project_review.profiles.evaluator import evaluate_with_profile

    profile = build_track_profile(track_id)
    if profile is None:
        return {"error": f"Unknown track: {track_id}"}

    # 临时注册到 BUILTIN_PROFILES 以便 evaluator 使用
    BUILTIN_PROFILES[profile.profile_id] = profile
    result = evaluate_with_profile(meta, agent_results, profile.profile_id)
    del BUILTIN_PROFILES[profile.profile_id]

    return result