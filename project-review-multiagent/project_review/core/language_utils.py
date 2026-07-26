"""语言检测与文件分析工具函数."""

import os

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
    """根据文件扩展名检测编程语言."""
    ext = os.path.splitext(filepath)[1].lower()
    return LANGUAGE_MAP.get(ext, "Unknown")


def count_lines(filepath: str) -> int:
    """统计文件行数."""
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return sum(1 for _ in f)
    except Exception:
        return 0


def estimate_complexity(filepath: str, lines: int) -> str:
    """基于文件行数给出复杂度估计."""
    if lines < 50:
        return "low"
    if lines < 200:
        return "medium"
    if lines < 500:
        return "high"
    return "very_high"