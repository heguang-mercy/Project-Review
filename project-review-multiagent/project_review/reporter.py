"""报告生成器 —— 将多智能体分析结果格式化为可读报告."""

import json
from typing import Any


GRADE_EMOJI = {
    "S": "[S]",
    "A": "[A]",
    "B": "[B]",
    "C": "[C]",
    "D": "[D]",
}

GRADE_COLOR = {
    "S": "\033[92m",  # 绿色
    "A": "\033[94m",  # 蓝色
    "B": "\033[93m",  # 黄色
    "C": "\033[91m",  # 红色
    "D": "\033[91m",  # 红色
}
RESET = "\033[0m"
BOLD = "\033[1m"


def generate_text_report(data: dict[str, Any]) -> str:
    """生成纯文本报告."""
    project = data["project"]
    results = data["results"]
    composite_score = data["composite_score"]
    composite_grade = data["composite_grade"]

    lines: list[str] = []
    lines.append("=" * 70)
    lines.append(f"  {BOLD}计算机项目多智能体审查报告{RESET}")
    lines.append("=" * 70)
    lines.append("")
    lines.append(f"  项目名称: {project['name']}")
    lines.append(f"  项目路径: {project['root_path']}")
    lines.append(f"  代码总量: {project['total_lines']:,} 行 | {project['total_files']} 个文件")
    lines.append(f"  Git 提交: {project['git_commits']} 次")
    lines.append("")
    lines.append("-" * 70)
    lines.append(f"  {BOLD}综合评分: {composite_score} / 100  等级: {composite_grade}{RESET}")
    lines.append("-" * 70)
    lines.append("")

    # 各智能体结果
    for i, result in enumerate(results, 1):
        grade = result["grade"]
        lines.append(f"  {BOLD}{i}. {result['agent_label']}{RESET}  "
                     f"评分: {result['overall_score']:.1f}/100  "
                     f"等级: {grade}")
        lines.append(f"     {result['summary']}")
        lines.append("")

        if result["strengths"]:
            lines.append("     [优势]")
            for s in result["strengths"]:
                lines.append(f"       + {s}")
            lines.append("")

        if result["weaknesses"]:
            lines.append("     [不足]")
            for w in result["weaknesses"]:
                lines.append(f"       - {w}")
            lines.append("")

        if result["suggestions"]:
            lines.append("     [建议]")
            for s in result["suggestions"]:
                lines.append(f"       > {s}")
            lines.append("")

        lines.append("")

    # 综合建议
    lines.append("=" * 70)
    lines.append(f"  {BOLD}综合建议{RESET}")
    lines.append("=" * 70)
    lines.append("")

    if composite_score >= 80:
        lines.append("  项目整体水平优秀，在多个维度表现突出。")
        lines.append("  建议：专注于打磨细节，准备推广材料，争取更大影响力。")
    elif composite_score >= 65:
        lines.append("  项目整体水平良好，有明确的改进方向。")
        lines.append("  建议：优先补充文档和测试，然后考虑技术创新。")
    elif composite_score >= 50:
        lines.append("  项目有基础但需要系统性提升。")
        lines.append("  建议：先完善 README、License、测试等基础工程实践，再增强技术深度。")
    else:
        lines.append("  项目需要大幅改进，目前各方面都不够完善。")
        lines.append("  建议：从项目定位开始重新规划，明确目标和受众后逐步完善。")

    lines.append("")
    lines.append("=" * 70)
    lines.append("  报告生成完毕")
    lines.append("=" * 70)

    return "\n".join(lines)


def generate_json_report(data: dict[str, Any]) -> str:
    """生成 JSON 格式报告."""
    return json.dumps(data, ensure_ascii=False, indent=2)


def generate_markdown_report(data: dict[str, Any]) -> str:
    """生成 Markdown 格式报告."""
    project = data["project"]
    results = data["results"]
    composite_score = data["composite_score"]
    composite_grade = data["composite_grade"]

    lines: list[str] = []
    lines.append(f"# 计算机项目多智能体审查报告")
    lines.append("")
    lines.append(f"## 项目概览")
    lines.append("")
    lines.append(f"| 指标 | 值 |")
    lines.append(f"|------|-----|")
    lines.append(f"| 项目名称 | {project['name']} |")
    lines.append(f"| 代码总量 | {project['total_lines']:,} 行 ({project['total_files']} 文件) |")
    lines.append(f"| Git 提交 | {project['git_commits']} 次 |")
    lines.append(f"| 编程语言 | {', '.join(f'{k}({v})' for k, v in project['languages'].items() if k not in ('Markdown', 'JSON', 'YAML', 'Unknown')) or '无'} |")
    lines.append(f"| README | {'有 (' + project['readme_quality_hint'] + ')' if project['has_readme'] else '无'} |")
    lines.append(f"| License | {'有' if project['has_license'] else '无'} |")
    lines.append(f"| 测试 | {'有' if project['has_tests'] else '无'} |")
    lines.append(f"| CI/CD | {'有' if project['has_ci'] else '无'} |")
    lines.append("")
    lines.append(f"## 综合评分")
    lines.append("")
    lines.append(f"**{composite_score} / 100**  (等级: **{composite_grade}**)")
    lines.append("")

    for result in results:
        lines.append(f"## {result['agent_label']}")
        lines.append("")
        lines.append(f"**评分**: {result['overall_score']:.1f} / 100 | **等级**: {result['grade']}")
        lines.append("")
        lines.append(f"> {result['summary']}")
        lines.append("")

        if result["strengths"]:
            lines.append("### 优势")
            for s in result["strengths"]:
                lines.append(f"- {s}")
            lines.append("")

        if result["weaknesses"]:
            lines.append("### 不足")
            for w in result["weaknesses"]:
                lines.append(f"- {w}")
            lines.append("")

        if result["suggestions"]:
            lines.append("### 改进建议")
            for s in result["suggestions"]:
                lines.append(f"- {s}")
            lines.append("")

    return "\n".join(lines)