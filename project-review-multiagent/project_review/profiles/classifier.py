"""项目类型分类器 —— 自动检测项目特征，推荐最佳评估场景."""

from dataclasses import dataclass, field
from typing import Any

from project_review.core.analyzer import ProjectMetadata
from project_review.profiles import ProfileDef, list_profiles, BUILTIN_PROFILES


# --- 项目类型指纹 ---

PROJECT_TYPE_FINGERPRINTS: dict[str, dict[str, Any]] = {
    "framework": {
        "label": "框架/库",
        "description": "开源框架或可复用库",
        "keywords": ["framework", "library", "sdk", "package", "module", "middleware", "plugin"],
        "file_patterns": ["setup.py", "pyproject.toml", "Cargo.toml", "package.json", "go.mod"],
        "structure_hints": ["src/", "lib/", "packages/"],
        "min_files": 10,
    },
    "dev_tool": {
        "label": "开发者工具",
        "description": "CLI工具、IDE插件、DevOps工具",
        "keywords": ["cli", "tool", "util", "devtools", "generator", "scaffold", "linter", "formatter"],
        "file_patterns": ["cli.py", "main.go", "index.js", "bin/"],
        "structure_hints": ["cmd/", "bin/"],
        "min_files": 5,
    },
    "ai_application": {
        "label": "AI 应用",
        "description": "基于 LLM/ML 的应用",
        "keywords": ["gpt", "llm", "chatgpt", "openai", "langchain", "agent", "rag", "transformer",
                     "neural", "model", "train", "inference", "pytorch", "tensorflow"],
        "file_patterns": ["model.py", "train.py", "inference.py", "checkpoint"],
        "structure_hints": ["models/", "checkpoints/", "data/"],
        "min_files": 5,
    },
    "tutorial": {
        "label": "教程/资源",
        "description": "教程、面试题、Awesome列表",
        "keywords": ["awesome", "tutorial", "guide", "handbook", "roadmap", "interview", "cheatsheet"],
        "file_patterns": ["README.md"],
        "structure_hints": [],
        "min_files": 1,
        "min_md_ratio": 0.3,  # Markdown 文件占比
    },
    "research": {
        "label": "研究论文代码",
        "description": "学术论文的官方实现",
        "keywords": ["paper", "arxiv", "conference", "benchmark", "reproduce", "SOTA", "experiment"],
        "file_patterns": ["paper.pdf", "arxiv", "README.md"],
        "structure_hints": ["experiments/", "results/", "figures/"],
        "min_files": 5,
    },
    "web_app": {
        "label": "Web 应用",
        "description": "全栈 Web 应用",
        "keywords": ["react", "vue", "django", "flask", "fastapi", "spring", "next", "nuxt"],
        "file_patterns": ["app.py", "server.py", "wsgi.py", "next.config.js"],
        "structure_hints": ["templates/", "static/", "pages/", "components/"],
        "min_files": 10,
    },
    "data_project": {
        "label": "数据项目",
        "description": "数据分析、可视化、ETL",
        "keywords": ["data", "analysis", "visualization", "etl", "pipeline", "dashboard", "report"],
        "file_patterns": ["analysis.py", "notebook.ipynb", "dashboard.py"],
        "structure_hints": ["data/", "notebooks/", "reports/"],
        "min_files": 5,
    },
    "security_tool": {
        "label": "安全工具",
        "description": "渗透测试、漏洞扫描、加密工具",
        "keywords": ["security", "exploit", "vulnerability", "encrypt", "decrypt", "penetration", "fuzz"],
        "file_patterns": ["exploit.py", "scanner.py", "poc.py"],
        "structure_hints": ["exploits/", "payloads/"],
        "min_files": 3,
    },
}


@dataclass
class ClassificationResult:
    """分类结果."""
    primary_type: str
    primary_label: str
    confidence: float
    all_scores: dict[str, float]
    recommended_competition_profiles: list[str] = field(default_factory=list)
    recommended_graduation_profiles: list[str] = field(default_factory=list)
    recommended_github_profiles: list[str] = field(default_factory=list)


def classify_project(meta: ProjectMetadata) -> ClassificationResult:
    """根据项目特征自动分类，返回最匹配的类型和推荐场景."""
    all_text = " ".join(f.path.lower() for f in meta.files)
    all_text += " " + meta.name.lower()
    all_text += " " + " ".join(d.lower() for d in meta.dependencies)
    all_text += " " + " ".join(meta.top_dirs)

    scores: dict[str, float] = {}
    for ptype, fingerprint in PROJECT_TYPE_FINGERPRINTS.items():
        score = _compute_type_score(meta, fingerprint, all_text)
        scores[ptype] = score

    # 归一化到 0-1
    max_score = max(scores.values()) if scores else 1.0
    if max_score > 0:
        normalized = {k: v / max_score for k, v in scores.items()}
    else:
        normalized = {k: 0.0 for k in scores}

    # 按分数排序
    sorted_types = sorted(normalized.items(), key=lambda x: -x[1])
    primary_type, primary_score = sorted_types[0]

    # 推荐场景
    recommended_competition = _recommend_competition_profiles(primary_type, meta, all_text)
    recommended_graduation = _recommend_graduation_profiles(primary_type, meta, all_text)
    recommended_github = _recommend_github_profiles(primary_type, meta, all_text)

    return ClassificationResult(
        primary_type=primary_type,
        primary_label=PROJECT_TYPE_FINGERPRINTS[primary_type]["label"],
        confidence=round(primary_score, 2),
        all_scores={k: round(v, 2) for k, v in sorted_types},
        recommended_competition_profiles=recommended_competition,
        recommended_graduation_profiles=recommended_graduation,
        recommended_github_profiles=recommended_github,
    )


def _compute_type_score(meta: ProjectMetadata, fingerprint: dict, all_text: str) -> float:
    """计算项目与某个类型的匹配分数."""
    score = 0.0

    # 关键词匹配
    kw_matches = sum(1 for kw in fingerprint["keywords"] if kw in all_text)
    if kw_matches > 0:
        score += min(kw_matches * 10, 40)

    # 文件模式匹配
    pattern_matches = 0
    for pattern in fingerprint["file_patterns"]:
        for f in meta.files:
            if pattern in f.path.lower():
                pattern_matches += 1
                break
    score += min(pattern_matches * 8, 24)

    # 目录结构匹配
    struct_matches = sum(1 for h in fingerprint["structure_hints"]
                         if any(h in d.lower() for d in meta.top_dirs))
    score += struct_matches * 10

    # 文件数量匹配
    if meta.total_files >= fingerprint.get("min_files", 1):
        score += 10

    # Markdown 占比（教程类特判）
    min_md = fingerprint.get("min_md_ratio", 0)
    if min_md > 0:
        md_count = meta.languages.get("Markdown", 0)
        if meta.total_files > 0 and md_count / meta.total_files >= min_md:
            score += 15

    return score


def _recommend_competition_profiles(project_type: str, meta: ProjectMetadata, all_text: str) -> list[str]:
    """推荐竞赛场景."""
    recommendations: list[tuple[str, float]] = []

    # 基于项目类型推荐
    type_to_competition = {
        "ai_application": [("competition/computer_design", 0.8), ("competition/challenge_cup", 0.7),
                           ("competition/internet_plus", 0.6)],
        "framework": [("competition/computer_design", 0.5), ("competition/service_innovation", 0.6)],
        "dev_tool": [("competition/computer_design", 0.6), ("competition/service_innovation", 0.5)],
        "research": [("competition/challenge_cup", 0.9), ("competition/computer_design", 0.5)],
        "web_app": [("competition/computer_design", 0.7), ("competition/internet_plus", 0.7),
                     ("competition/service_innovation", 0.6)],
        "security_tool": [("competition/infosec", 0.95), ("competition/challenge_cup", 0.5)],
        "data_project": [("competition/computer_design", 0.6), ("competition/challenge_cup", 0.5)],
    }

    recs = type_to_competition.get(project_type, [("competition/computer_design", 0.5)])
    return [r[0] for r in sorted(recs, key=lambda x: -x[1])]


def _recommend_graduation_profiles(project_type: str, meta: ProjectMetadata, all_text: str) -> list[str]:
    """推荐毕设场景."""
    type_to_major = {
        "ai_application": [("graduation/ai_bachelor", 0.9), ("graduation/cs_bachelor", 0.6)],
        "framework": [("graduation/se_bachelor", 0.8), ("graduation/cs_bachelor", 0.6)],
        "dev_tool": [("graduation/se_bachelor", 0.8), ("graduation/cs_bachelor", 0.5)],
        "research": [("graduation/cs_bachelor", 0.9), ("graduation/ai_bachelor", 0.7)],
        "web_app": [("graduation/se_bachelor", 0.9), ("graduation/cs_bachelor", 0.5)],
        "security_tool": [("graduation/cybersec_bachelor", 0.95), ("graduation/cs_bachelor", 0.5)],
        "data_project": [("graduation/ds_bachelor", 0.9), ("graduation/cs_bachelor", 0.5)],
        "tutorial": [("graduation/cs_bachelor", 0.4)],
    }
    recs = type_to_major.get(project_type, [("graduation/cs_bachelor", 0.5)])
    return [r[0] for r in sorted(recs, key=lambda x: -x[1])]


def _recommend_github_profiles(project_type: str, meta: ProjectMetadata, all_text: str) -> list[str]:
    """推荐 GitHub 项目类型."""
    type_to_github = {
        "ai_application": "github/ai_application",
        "framework": "github/framework",
        "dev_tool": "github/dev_tool",
        "tutorial": "github/tutorial",
        "research": "github/research",
        "web_app": "github/dev_tool",
        "data_project": "github/tutorial",
        "security_tool": "github/dev_tool",
    }
    profile_id = type_to_github.get(project_type, "github/dev_tool")
    return [profile_id]