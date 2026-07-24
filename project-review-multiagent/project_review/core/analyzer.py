"""核心模块：项目分析器 —— 扫描项目并提取结构化信息."""

import os
import json
import re
from pathlib import Path
from typing import Any
from dataclasses import dataclass, field, asdict


@dataclass
class FileInfo:
    path: str
    language: str
    lines: int
    size_bytes: int
    complexity_hint: str = ""


@dataclass
class ProjectMetadata:
    """项目元数据，供各智能体分析使用."""

    name: str
    root_path: str
    total_files: int = 0
    total_lines: int = 0
    languages: dict[str, int] = field(default_factory=dict)  # language -> file count
    files: list[FileInfo] = field(default_factory=list)
    has_readme: bool = False
    has_license: bool = False
    has_tests: bool = False
    has_ci: bool = False
    has_docs: bool = False
    has_config: bool = False
    has_gitignore: bool = False
    git_commits: int = 0
    git_branches: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    top_dirs: list[str] = field(default_factory=list)
    readme_lines: int = 0
    readme_quality_hint: str = ""

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["languages"] = dict(self.languages)
        d["files"] = [asdict(f) for f in self.files]
        return d


LANGUAGE_MAP = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript(React)",
    ".jsx": "JavaScript(React)",
    ".java": "Java",
    ".kt": "Kotlin",
    ".go": "Go",
    ".rs": "Rust",
    ".cpp": "C++",
    ".c": "C",
    ".h": "C/C++ Header",
    ".hpp": "C++ Header",
    ".cs": "C#",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".vue": "Vue",
    ".svelte": "Svelte",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".less": "Less",
    ".sql": "SQL",
    ".sh": "Shell",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".json": "JSON",
    ".toml": "TOML",
    ".md": "Markdown",
    ".m": "Objective-C",
    ".mm": "Objective-C++",
    ".r": "R",
    ".dart": "Dart",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".erl": "Erlang",
    ".hs": "Haskell",
    ".scala": "Scala",
    ".clj": "Clojure",
    ".lua": "Lua",
    ".zig": "Zig",
    ".nim": "Nim",
    ".ml": "OCaml",
}

IGNORED_DIRS = {
    ".git", "__pycache__", "node_modules", ".venv", "venv",
    ".idea", ".vscode", "target", "build", "dist", ".next",
    ".nuxt", ".cache", "vendor", ".tox", ".eggs", "*.egg-info",
    "coverage", ".pytest_cache", ".mypy_cache", ".ruff_cache",
}

CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".kt", ".go",
    ".rs", ".cpp", ".c", ".h", ".hpp", ".cs", ".rb", ".php",
    ".swift", ".vue", ".svelte", ".dart", ".ex", ".exs", ".erl",
    ".hs", ".scala", ".clj", ".lua", ".zig", ".nim", ".ml",
    ".m", ".mm", ".r", ".sql", ".sh",
}


def detect_language(filepath: str) -> str:
    ext = os.path.splitext(filepath)[1].lower()
    return LANGUAGE_MAP.get(ext, "Unknown")


def count_lines(filepath: str) -> int:
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return sum(1 for _ in f)
    except Exception:
        return 0


def estimate_complexity(filepath: str, lines: int) -> str:
    """基于文件大小给出复杂度估计."""
    if lines < 50:
        return "low"
    if lines < 200:
        return "medium"
    if lines < 500:
        return "high"
    return "very_high"


def analyze_project(root_path: str) -> ProjectMetadata:
    """扫描项目目录，提取结构化元数据."""
    root = Path(root_path).resolve()
    meta = ProjectMetadata(
        name=root.name,
        root_path=str(root),
    )
    top_dirs_set: set[str] = set()

    for dirpath, dirnames, filenames in os.walk(str(root)):
        # 过滤忽略目录
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]

        rel_dir = os.path.relpath(dirpath, str(root))
        if rel_dir == ".":
            top_dirs_set.update(dirnames)
            for fname in filenames:
                if fname.lower() == "readme.md":
                    meta.has_readme = True
                if fname.lower() == "license" or fname.lower() == "license.md":
                    meta.has_license = True
                if fname.lower() == ".gitignore":
                    meta.has_gitignore = True

        for fname in filenames:
            fpath = os.path.join(dirpath, fname)
            rel_path = os.path.relpath(fpath, str(root))
            lang = detect_language(fname)
            lines = count_lines(fpath)
            size = os.path.getsize(fpath) if os.path.exists(fpath) else 0

            meta.total_files += 1
            meta.total_lines += lines
            meta.languages[lang] = meta.languages.get(lang, 0) + 1

            if lang != "Unknown" and lang != "Markdown":
                complexity = estimate_complexity(fpath, lines)
                meta.files.append(FileInfo(
                    path=rel_path,
                    language=lang,
                    lines=lines,
                    size_bytes=size,
                    complexity_hint=complexity,
                ))

            # 检测关键文件
            if "test" in fname.lower() or "spec" in fname.lower():
                meta.has_tests = True
            if "doc" in rel_dir.lower() or "docs" in rel_dir.lower():
                meta.has_docs = True
            if "config" in fname.lower() or fname in (
                "pyproject.toml", "package.json", "Cargo.toml",
                "go.mod", "pom.xml", "build.gradle", "Makefile",
                "CMakeLists.txt", "Dockerfile", "docker-compose.yml",
                ".eslintrc", ".prettierrc", "tsconfig.json",
            ):
                meta.has_config = True
            if ".github/workflows" in rel_dir or ".gitlab-ci.yml" in fname or "Jenkinsfile" in fname:
                meta.has_ci = True

    meta.top_dirs = sorted(top_dirs_set)

    # 检查 README 质量
    readme_path = root / "README.md"
    if readme_path.exists():
        meta.readme_lines = count_lines(str(readme_path))
        if meta.readme_lines > 100:
            meta.readme_quality_hint = "详细"
        elif meta.readme_lines > 30:
            meta.readme_quality_hint = "一般"
        else:
            meta.readme_quality_hint = "简陋"

    # 尝试获取 git 信息
    try:
        import subprocess
        result = subprocess.run(
            ["git", "-C", str(root), "rev-list", "--count", "HEAD"],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0:
            meta.git_commits = int(result.stdout.strip())
    except Exception:
        pass

    try:
        import subprocess
        result = subprocess.run(
            ["git", "-C", str(root), "branch", "--format=%(refname:short)"],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0:
            meta.git_branches = [b.strip() for b in result.stdout.strip().split("\n") if b.strip()]
    except Exception:
        pass

    # 提取依赖信息
    meta.dependencies = _extract_dependencies(root)

    return meta


def _extract_dependencies(root: Path) -> list[str]:
    deps: list[str] = []
    dep_files = [
        (root / "requirements.txt", "pip"),
        (root / "pyproject.toml", "pip"),
        (root / "package.json", "npm"),
        (root / "Cargo.toml", "cargo"),
        (root / "go.mod", "go"),
    ]
    for dep_file, manager in dep_files:
        if dep_file.exists():
            try:
                content = dep_file.read_text(encoding="utf-8", errors="ignore")
                lines = content.split("\n")
                for line in lines[:30]:
                    line = line.strip()
                    if line and not line.startswith("#") and not line.startswith("["):
                        if manager == "npm" and '"' in line:
                            deps.append(line.strip().strip('",'))
                        elif manager != "npm":
                            dep_name = line.split("==")[0].split(">=")[0].split("<")[0].strip()
                            if dep_name and not dep_name.startswith("["):
                                deps.append(dep_name)
            except Exception:
                pass
    return deps[:20]