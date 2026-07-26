"""GitHub 项目分类器增强 —— 不同项目类型匹配不同 Star 增长逻辑.

不同项目类型在 GitHub 上的 Star 增长模式截然不同:
- 框架/库: 线性+阶梯增长，依赖文档和社区运营
- 开发者工具: 爆发式增长，解决痛点后快速传播
- AI 应用: 病毒式传播，热点驱动
- 教程/资源: 长尾效应，持续积累
- 研究论文代码: 论文驱动，会议发表后爆发
- Web 应用: 展示型项目，Demo 驱动
- 数据项目: 内容驱动，需要持续更新
- 安全工具: 特定场景驱动，实战验证

本模块根据项目类型，预测 Star 增长潜力，并给出针对性的优化建议。
"""

from dataclasses import dataclass, field
from typing import Any

from project_review.core.analyzer import ProjectMetadata
from project_review.profiles.classifier import PROJECT_TYPE_FINGERPRINTS, classify_project


# ============================================================
# Star 增长模式定义
# ============================================================

@dataclass
class StarGrowthPattern:
    """Star 增长模式."""
    pattern_type: str          # linear / explosive / viral / long_tail / paper_driven / demo_driven / content_driven / scenario_driven
    pattern_name: str
    description: str
    # 增长因子
    growth_factors: dict[str, float] = field(default_factory=dict)
    # 该模式下的关键成功因素
    key_success_factors: list[str] = field(default_factory=list)
    # 常见陷阱
    common_pitfalls: list[str] = field(default_factory=list)
    # 典型例子
    typical_examples: list[str] = field(default_factory=list)
    # 里程碑预测（月数 → 预期 Star 数）
    milestones: dict[int, tuple[int, int]] = field(default_factory=dict)


# ============================================================
# 8 种 Star 增长模式
# ============================================================

STAR_PATTERNS: dict[str, StarGrowthPattern] = {
    "linear": StarGrowthPattern(
        pattern_type="linear",
        pattern_name="线性阶梯增长",
        description="每次发布新版本带来一波 Star 增长，长期积累。适合框架/库项目。",
        growth_factors={
            "文档质量": 0.25,
            "API 设计": 0.20,
            "版本管理": 0.15,
            "社区运营": 0.20,
            "生态兼容": 0.20,
        },
        key_success_factors=[
            "完善的 API 文档和入门指南",
            "定期发布版本，保持更新节奏",
            "快速响应 Issue 和 PR",
            "提供丰富的示例代码",
            "与主流框架/工具集成",
        ],
        common_pitfalls=[
            "API 频繁变动导致用户流失",
            "文档过时或缺失",
            "长期不更新被替代",
            "Issue 堆积无人处理",
        ],
        typical_examples=["React", "Vue.js", "FastAPI", "LangChain"],
        milestones={
            1: (50, 200),
            3: (200, 1000),
            6: (500, 5000),
            12: (2000, 20000),
        },
    ),
    "explosive": StarGrowthPattern(
        pattern_type="explosive",
        pattern_name="爆发式增长",
        description="解决明确痛点后快速传播，初期增长迅猛。适合开发者工具。",
        growth_factors={
            "痛点解决": 0.35,
            "易用性": 0.25,
            "传播性": 0.20,
            "跨平台": 0.10,
            "社区运营": 0.10,
        },
        key_success_factors=[
            "解决高频、真实的开发者痛点",
            "一键安装/使用，零配置",
            "制作高质量 GIF/Demo 展示",
            "在 Hacker News / Reddit / V2EX 等平台发布",
            "提供 CLI 工具，降低使用门槛",
        ],
        common_pitfalls=[
            "功能过于小众，受众有限",
            "没有持续维护，热度过后无人问津",
            "安装/配置复杂，劝退用户",
            "缺少对比竞品的优势说明",
        ],
        typical_examples=["tldr", "fzf", "ripgrep", "zoxide"],
        milestones={
            1: (100, 1000),
            3: (1000, 10000),
            6: (5000, 30000),
            12: (10000, 50000),
        },
    ),
    "viral": StarGrowthPattern(
        pattern_type="viral",
        pattern_name="病毒式传播",
        description="AI/热点相关项目，在社交媒体上快速传播，短期爆发力强。适合 AI 应用。",
        growth_factors={
            "热点契合": 0.30,
            "效果惊艳": 0.25,
            "Demo 体验": 0.20,
            "可玩性": 0.15,
            "社区传播": 0.10,
        },
        key_success_factors=[
            "紧跟 AI 热点（如 GPT、Stable Diffusion 等）",
            "提供在线 Demo（HuggingFace Spaces / Vercel）",
            "制作病毒式传播的 Demo 视频/GIF",
            "在 Twitter/X 上积极宣传",
            "README 第一屏展示效果截图",
        ],
        common_pitfalls=[
            "热点过后无人问津",
            "Demo 效果好但实际效果差",
            "没有技术深度，被快速复制",
            "依赖第三方 API，不稳定",
        ],
        typical_examples=["AutoGPT", "gpt4all", "whisper", "Fooocus"],
        milestones={
            1: (100, 3000),
            3: (500, 15000),
            6: (1000, 30000),
            12: (2000, 50000),
        },
    ),
    "long_tail": StarGrowthPattern(
        pattern_type="long_tail",
        pattern_name="长尾持续增长",
        description="内容驱动型项目，持续的 Star 流入，时间越长越有价值。适合教程/资源。",
        growth_factors={
            "内容质量": 0.35,
            "覆盖面": 0.25,
            "组织性": 0.20,
            "更新频率": 0.10,
            "社区贡献": 0.10,
        },
        key_success_factors=[
            "内容准确、全面、有深度",
            "良好的目录结构和导航",
            "定期更新，保持内容时效性",
            "接受社区贡献，扩大覆盖面",
            "SEO 优化，让搜索能发现",
        ],
        common_pitfalls=[
            "内容质量参差不齐",
            "一次发布后不再更新",
            "结构混乱，难以查找",
            "抄袭他人内容，没有原创性",
        ],
        typical_examples=["awesome-*", "free-programming-books", "developer-roadmap", "system-design-primer"],
        milestones={
            1: (50, 300),
            3: (200, 2000),
            6: (500, 10000),
            12: (2000, 50000),
        },
    ),
    "paper_driven": StarGrowthPattern(
        pattern_type="paper_driven",
        pattern_name="论文驱动增长",
        description="论文发表后带来关注，需要可复现性和清晰的代码。适合研究论文代码。",
        growth_factors={
            "可复现性": 0.30,
            "论文影响力": 0.25,
            "代码质量": 0.20,
            "文档清晰度": 0.15,
            "基准对比": 0.10,
        },
        key_success_factors=[
            "提供一键运行的实验脚本",
            "提供预训练模型权重下载",
            "提供详细的实验配置说明",
            "在论文中引用代码仓库",
            "在 Papers With Code 上注册",
        ],
        common_pitfalls=[
            "实验无法复现，失去信任",
            "依赖版本未锁定，环境配不通",
            "代码与论文描述不一致",
            "没有预训练权重，需要自己训练",
        ],
        typical_examples=["transformers", "pytorch-image-models", "segment-anything", "llama"],
        milestones={
            1: (20, 500),
            3: (100, 3000),
            6: (500, 10000),
            12: (1000, 30000),
        },
    ),
    "demo_driven": StarGrowthPattern(
        pattern_type="demo_driven",
        pattern_name="Demo 驱动增长",
        description="通过在线 Demo 展示效果，视觉冲击力决定传播力。适合 Web 应用/展示型项目。",
        growth_factors={
            "Demo 效果": 0.30,
            "视觉设计": 0.25,
            "功能完整性": 0.20,
            "部署便捷": 0.15,
            "文档质量": 0.10,
        },
        key_success_factors=[
            "提供在线 Demo（Vercel/Netlify/Cloudflare）",
            "README 中有多张高质量截图",
            "GIF 动图展示核心功能",
            "一键部署到 Vercel 等平台",
            "响应式设计，移动端友好",
        ],
        common_pitfalls=[
            "Demo 好看但功能不完整",
            "没有提供自部署方案",
            "移动端体验差",
            "加载速度慢",
        ],
        typical_examples=["novu", "cal.com", "plane", "appwrite"],
        milestones={
            1: (50, 500),
            3: (300, 5000),
            6: (1000, 20000),
            12: (3000, 50000),
        },
    ),
    "content_driven": StarGrowthPattern(
        pattern_type="content_driven",
        pattern_name="内容驱动增长",
        description="数据/分析类项目，通过持续产出的数据内容吸引关注。适合数据项目。",
        growth_factors={
            "数据价值": 0.30,
            "分析深度": 0.25,
            "可视化": 0.20,
            "更新频率": 0.15,
            "可复现性": 0.10,
        },
        key_success_factors=[
            "提供独特且有价值的数据洞察",
            "精美的数据可视化",
            "定期更新数据和分析",
            "提供数据来源和采集方法",
            "Jupyter Notebook 交互式展示",
        ],
        common_pitfalls=[
            "数据来源不可靠",
            "分析结论过于浅显",
            "可视化效果差",
            "数据过期不更新",
        ],
        typical_examples=["covid-19-data", "deep-learning-drizzle", "ml-surveys"],
        milestones={
            1: (30, 300),
            3: (100, 2000),
            6: (500, 8000),
            12: (1000, 20000),
        },
    ),
    "scenario_driven": StarGrowthPattern(
        pattern_type="scenario_driven",
        pattern_name="场景驱动增长",
        description="特定安全场景的工具，在安全社区内传播。适合安全工具。",
        growth_factors={
            "实用性": 0.30,
            "技术含量": 0.25,
            "场景覆盖": 0.20,
            "文档质量": 0.15,
            "社区认可": 0.10,
        },
        key_success_factors=[
            "在安全社区（如安全客、FreeBuf）宣传",
            "提供靶场环境供测试",
            "发布 CTF Writeup 附带工具",
            "在 Black Hat / DEF CON 等会议展示",
            "提供 Docker 镜像方便部署",
        ],
        common_pitfalls=[
            "工具过于专业，受众太小",
            "没有持续更新对抗新防御",
            "缺少使用文档和示例",
            "法律风险未做说明",
        ],
        typical_examples=["sqlmap", "nuclei", "metasploit", "BurpSuite extensions"],
        milestones={
            1: (20, 200),
            3: (100, 1000),
            6: (300, 5000),
            12: (1000, 15000),
        },
    ),
}


# ============================================================
# 项目类型 → 增长模式映射
# ============================================================

TYPE_TO_PATTERN = {
    "framework": "linear",
    "dev_tool": "explosive",
    "ai_application": "viral",
    "tutorial": "long_tail",
    "research": "paper_driven",
    "web_app": "demo_driven",
    "data_project": "content_driven",
    "security_tool": "scenario_driven",
}


@dataclass
class StarPrediction:
    """Star 预测结果."""
    project_type: str
    project_type_label: str
    pattern: StarGrowthPattern
    score: float              # 0-100 综合评分
    grade: str                # S/A/B/C/D
    star_estimate: dict[int, int]  # 月份 → 预计 Star 数
    star_range: dict[int, tuple[int, int]]  # 月份 → 预计范围
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]
    action_items: list[dict[str, Any]]  # 具体可执行行动


def predict_star_potential(meta: ProjectMetadata) -> StarPrediction:
    """根据项目类型预测 Star 增长潜力."""
    classification = classify_project(meta)
    project_type = classification.primary_type
    pattern_type = TYPE_TO_PATTERN.get(project_type, "linear")
    pattern = STAR_PATTERNS[pattern_type]

    # 计算综合评分
    score = _compute_star_score(meta, pattern)

    # 等级
    grade = _score_to_grade(score)

    # Star 预估
    star_estimate = _estimate_stars(score, pattern, meta)

    # 优劣势分析
    strengths, weaknesses = _analyze_star_factors(meta, pattern)

    # 建议
    suggestions = _generate_star_suggestions(meta, pattern, weaknesses)

    # 可执行行动
    action_items = _generate_action_items(meta, pattern, weaknesses)

    return StarPrediction(
        project_type=project_type,
        project_type_label=classification.primary_label,
        pattern=pattern,
        score=round(score, 1),
        grade=grade,
        star_estimate=star_estimate,
        star_range=pattern.milestones,
        strengths=strengths,
        weaknesses=weaknesses,
        suggestions=suggestions,
        action_items=action_items,
    )


def _compute_star_score(meta: ProjectMetadata, pattern: StarGrowthPattern) -> float:
    """根据增长模式因子计算 Star 潜力评分."""
    score = 50.0  # 基础分

    # README 质量
    if meta.has_readme:
        if meta.readme_lines > 100:
            score += 15
        elif meta.readme_lines > 30:
            score += 10
        else:
            score += 5

    # License
    if meta.has_license:
        score += 5

    # 测试
    if meta.has_tests:
        score += 5

    # CI/CD
    if meta.has_ci:
        score += 5

    # 文档
    if meta.has_docs:
        score += 5

    # 代码量（太小不靠谱，太大难上手）
    if 1000 < meta.total_lines < 50000:
        score += 5
    elif meta.total_lines < 200:
        score -= 10

    # 文件数量
    if 20 < meta.total_files < 500:
        score += 5
    elif meta.total_files < 5:
        score -= 10

    # 模式特定调整
    all_text = " ".join(f.path.lower() for f in meta.files)
    all_text += " " + meta.name.lower()

    # 根据模式检测关键因子
    if pattern.pattern_type == "linear":
        # 框架：检查是否有 setup.py / pyproject.toml 等
        has_package = any(f.path.endswith(("setup.py", "pyproject.toml", "Cargo.toml", "package.json", "go.mod"))
                          for f in meta.files)
        if has_package:
            score += 5
        # 检查 API 文档
        if "api" in all_text or "docs" in all_text:
            score += 5

    elif pattern.pattern_type == "explosive":
        # 工具：检查 CLI 入口
        has_cli = any(f.path.endswith(("cli.py", "main.py", "main.go", "index.js"))
                      for f in meta.files)
        if has_cli:
            score += 5
        # 简单安装
        has_simple_install = any(d in all_text for d in ["pip install", "npm install", "go install", "cargo install"])
        has_simple_install |= meta.has_config
        if has_simple_install:
            score += 5

    elif pattern.pattern_type == "viral":
        # AI 应用：检查是否有在线 Demo 链接
        if "demo" in all_text or "huggingface" in all_text or "streamlit" in all_text or "gradio" in all_text:
            score += 10
        # 检查 README 中是否有图片
        if meta.has_readme and meta.readme_lines > 50:
            score += 5

    elif pattern.pattern_type == "long_tail":
        # 教程：检查内容组织
        if meta.has_readme and meta.readme_lines > 100:
            score += 10
        md_count = meta.languages.get("Markdown", 0)
        if md_count > 5:
            score += 5

    elif pattern.pattern_type == "paper_driven":
        # 研究：检查实验脚本
        has_experiment = any("experiment" in f.path.lower() or "train" in f.path.lower()
                            for f in meta.files)
        if has_experiment:
            score += 5
        if "checkpoint" in all_text or "weights" in all_text:
            score += 5

    elif pattern.pattern_type == "demo_driven":
        # Web 应用：检查部署配置
        has_deploy = any(f.path.endswith(("Dockerfile", "docker-compose.yml", "vercel.json"))
                         for f in meta.files)
        if has_deploy:
            score += 5
        if meta.has_ci:
            score += 5

    elif pattern.pattern_type == "content_driven":
        # 数据项目：检查数据分析文件
        has_notebook = any(f.path.endswith(".ipynb") for f in meta.files)
        if has_notebook:
            score += 5
        has_viz = any(v in all_text for v in ["visualization", "plot", "chart", "dashboard", "matplotlib", "echarts"])
        if has_viz:
            score += 5

    elif pattern.pattern_type == "scenario_driven":
        # 安全工具：检查安全相关文件
        has_docker = any("docker" in f.path.lower() for f in meta.files)
        if has_docker:
            score += 3
        if meta.has_readme and meta.readme_lines > 30:
            score += 5

    return min(max(score, 0), 100)


def _estimate_stars(score: float, pattern: StarGrowthPattern, meta: ProjectMetadata) -> dict[int, int]:
    """根据评分和增长模式预估各月 Star 数."""
    estimate: dict[int, int] = {}

    # 项目准备度：基于项目完整性计算
    readiness = 0.0
    if meta.has_readme:
        readiness += 0.25
        if meta.readme_lines > 50:
            readiness += 0.15
    if meta.has_license:
        readiness += 0.15
    if meta.has_tests:
        readiness += 0.10
    if meta.has_ci:
        readiness += 0.10
    if meta.has_docs:
        readiness += 0.10
    if meta.has_config:
        readiness += 0.05
    # 规模因子
    if meta.total_lines > 5000:
        readiness += 0.10
    elif meta.total_lines > 1000:
        readiness += 0.05
    if meta.total_files > 20:
        readiness += 0.05
    readiness = max(0.1, min(1.0, readiness))

    for month, (lo, hi) in pattern.milestones.items():
        # 使用平方映射，低分区间拉开差距
        score_ratio = (score / 100) ** 2
        # 结合准备度
        ratio = score_ratio * readiness
        est = int(lo + (hi - lo) * ratio)
        estimate[month] = max(est, lo)
    return estimate


def _score_to_grade(score: float) -> str:
    if score >= 90:
        return "S"
    elif score >= 80:
        return "A"
    elif score >= 65:
        return "B"
    elif score >= 50:
        return "C"
    return "D"


def _analyze_star_factors(meta: ProjectMetadata, pattern: StarGrowthPattern) -> tuple[list[str], list[str]]:
    """分析 Star 潜力因素."""
    strengths: list[str] = []
    weaknesses: list[str] = []

    if meta.has_readme and meta.readme_lines > 100:
        strengths.append("README 文档详细，有利于用户快速了解项目")
    elif not meta.has_readme:
        weaknesses.append("缺少 README，用户无法快速了解项目价值")
    elif meta.readme_lines < 30:
        weaknesses.append("README 过于简陋，建议补充更多内容")

    if meta.has_license:
        strengths.append("有开源许可证，降低使用顾虑")
    else:
        weaknesses.append("缺少开源许可证，企业和严肃用户会犹豫")

    if meta.has_tests:
        strengths.append("有测试代码，代码质量有保障")
    else:
        weaknesses.append("缺少测试代码，影响代码可信度")

    if meta.has_ci:
        strengths.append("有 CI/CD 配置，项目工程化程度高")

    if meta.total_files < 5:
        weaknesses.append("项目文件过少，可能功能不够完整")
    elif meta.total_files > 500:
        weaknesses.append("项目过于庞大，新用户上手门槛高")

    # 模式特定分析
    if pattern.pattern_type == "viral":
        all_text = " ".join(f.path.lower() for f in meta.files)
        if "demo" not in all_text and "huggingface" not in all_text:
            weaknesses.append("AI 项目缺少在线 Demo，建议部署到 HuggingFace Spaces")
        else:
            strengths.append("有在线 Demo，利于病毒式传播")

    elif pattern.pattern_type == "linear":
        if not meta.has_config:
            weaknesses.append("缺少包管理配置，不利于作为库被安装")
        else:
            strengths.append("有包管理配置，便于安装和使用")

    elif pattern.pattern_type == "explosive":
        all_text = " ".join(f.path.lower() for f in meta.files)
        if "install" not in all_text and "getting started" not in all_text:
            weaknesses.append("缺少快速安装指南，建议在 README 中添加")
        else:
            strengths.append("有明确的安装说明，降低上手门槛")

    return strengths, weaknesses


def _generate_star_suggestions(
    meta: ProjectMetadata,
    pattern: StarGrowthPattern,
    weaknesses: list[str],
) -> list[str]:
    """生成 Star 增长建议."""
    suggestions: list[str] = []

    if not meta.has_readme or meta.readme_lines < 50:
        suggestions.append("完善 README：添加项目简介、安装指南、使用示例、效果截图、API 文档")

    if not meta.has_license:
        suggestions.append("添加开源许可证（推荐 MIT 或 Apache 2.0）")

    if not meta.has_tests:
        suggestions.append("添加测试代码，提升项目可信度")

    suggestions.extend(pattern.key_success_factors[:3])
    suggestions.extend([f"避免: {p}" for p in pattern.common_pitfalls[:2]])

    return suggestions


def _generate_action_items(
    meta: ProjectMetadata,
    pattern: StarGrowthPattern,
    weaknesses: list[str],
) -> list[dict[str, Any]]:
    """生成可执行行动项."""
    actions: list[dict[str, Any]] = []

    if not meta.has_readme:
        actions.append({
            "priority": "high",
            "action": "创建 README.md",
            "detail": "包含: 项目简介、安装指南、快速开始、API 文档、效果截图、贡献指南",
            "effort": "2-4小时",
        })
    elif meta.readme_lines < 50:
        actions.append({
            "priority": "high",
            "action": "丰富 README.md 内容",
            "detail": "补充: 安装指南、使用示例、效果展示、常见问题",
            "effort": "1-2小时",
        })

    if not meta.has_license:
        actions.append({
            "priority": "high",
            "action": "添加 LICENSE 文件",
            "detail": "在项目根目录添加 LICENSE 文件，推荐 MIT 或 Apache 2.0",
            "effort": "5分钟",
        })

    if pattern.pattern_type == "viral":
        actions.append({
            "priority": "high",
            "action": "部署在线 Demo",
            "detail": "部署到 HuggingFace Spaces / Vercel / Streamlit Cloud，让用户无需安装即可体验",
            "effort": "1-2小时",
        })
        actions.append({
            "priority": "medium",
            "action": "制作 Demo GIF/视频",
            "detail": "录制 30 秒以内的效果演示 GIF，放在 README 第一屏",
            "effort": "30分钟",
        })

    elif pattern.pattern_type == "linear":
        actions.append({
            "priority": "medium",
            "action": "编写 API 参考文档",
            "detail": "使用 Sphinx / MkDocs / Docusaurus 生成 API 文档站点",
            "effort": "2-4小时",
        })

    elif pattern.pattern_type == "explosive":
        actions.append({
            "priority": "high",
            "action": "简化安装流程",
            "detail": "确保一行命令即可安装，提供 pip/npm/go install 等安装方式",
            "effort": "1小时",
        })

    return actions


def compare_star_patterns(meta: ProjectMetadata) -> list[dict[str, Any]]:
    """跨模式对比 Star 潜力，展示不同项目类型下的 Star 预测差异."""
    results = []
    classification = classify_project(meta)
    all_scores = classification.all_scores

    for ptype, pattern_type in TYPE_TO_PATTERN.items():
        if ptype not in all_scores:
            continue
        pattern = STAR_PATTERNS[pattern_type]
        score = _compute_star_score(meta, pattern)
        type_confidence = all_scores.get(ptype, 0)
        # 综合: 类型匹配度 × 模式评分
        composite = type_confidence * score / 100
        results.append({
            "project_type": ptype,
            "project_label": PROJECT_TYPE_FINGERPRINTS[ptype]["label"],
            "type_confidence": type_confidence,
            "star_score": round(score, 1),
            "composite_score": round(composite, 1),
            "pattern_name": pattern.pattern_name,
            "grade": _score_to_grade(score),
            "star_estimate_6m": _estimate_stars(score, pattern, meta).get(6, 0),
        })

    return sorted(results, key=lambda x: -x["composite_score"])