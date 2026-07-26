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


def generate_profile_report(data: dict[str, Any], fmt: str = "text") -> str:
    """生成场景化评估报告."""
    profile_eval = data.get("profile_evaluation", {})

    if fmt == "json":
        import json
        return json.dumps(data, ensure_ascii=False, indent=2)

    if fmt == "markdown":
        return _generate_profile_markdown(data, profile_eval)
    return _generate_profile_text(data, profile_eval)


def _generate_profile_text(data: dict[str, Any], pe: dict[str, Any]) -> str:
    """生成场景化文本报告."""
    project = data["project"]
    lines: list[str] = []
    lines.append("=" * 70)
    lines.append(f"  {BOLD}计算机项目多智能体审查报告（场景化评估）{RESET}")
    lines.append("=" * 70)
    lines.append("")
    lines.append(f"  项目名称: {project['name']}")
    lines.append(f"  代码总量: {project['total_lines']:,} 行 | {project['total_files']} 个文件")
    lines.append("")

    lines.append("-" * 70)
    lines.append(f"  {BOLD}通用评分: {data['composite_score']} / 100  等级: {data['composite_grade']}{RESET}")
    lines.append("-" * 70)
    lines.append("")

    for r in data["results"]:
        lines.append(f"  {r['agent_label']}: {r['overall_score']:.1f} ({r['grade']})  {r['summary']}")
    lines.append("")

    classification = pe.get("classification")
    if classification:
        lines.append("=" * 70)
        lines.append(f"  {BOLD}项目类型识别{RESET}")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  主类型: {classification['primary_label']}")
        lines.append(f"  置信度: {classification['confidence']:.0%}")
        lines.append("")
        lines.append("  类型匹配分数:")
        for ptype, score in sorted(classification["all_type_scores"].items(), key=lambda x: -x[1]):
            pct = int(score * 100) if score <= 1 else int(score)
            bar_len = int(pct / 5) or 1
            bar = "█" * bar_len + "░" * (20 - bar_len)
            lines.append(f"    {ptype:20s} {bar} {pct:.0f}%")
        lines.append("")

    _append_profile_section(lines, "学科竞赛场景评估", pe.get("competition_evaluations", []))
    _append_profile_section(lines, "毕业设计场景评估", pe.get("graduation_evaluations", []))
    _append_profile_section(lines, "GitHub 场景评估", pe.get("github_evaluations", []))

    return "\n".join(lines)


def _append_profile_section(lines: list[str], title: str, evaluations: list[dict[str, Any]]):
    if not evaluations:
        return
    lines.append("=" * 70)
    lines.append(f"  {BOLD}{title}{RESET}")
    lines.append("=" * 70)
    lines.append("")

    for ev in evaluations:
        lines.append(f"  [{ev['profile_name']}]  最终评分: {ev['final_score']} ({ev['final_grade']})")
        lines.append(f"  加权分: {ev['weighted_score']} | 加分: +{ev['bonus_total']} | 扣分: {ev['penalty_total']}")
        lines.append("")
        lines.append("  维度评分:")
        for dim in ev["dimension_details"]:
            bar = "█" * int(dim["score"] / 10) + "░" * (10 - int(dim["score"] / 10))
            lines.append(f"    {dim['name']:16s} {bar} {dim['score']:.0f} (权重 {dim['weight']:.0%})")
        lines.append("")

        if ev.get("keyword_matches"):
            lines.append("  关键词匹配:")
            for cat, kws in ev["keyword_matches"].items():
                lines.append(f"    [{cat}]: {', '.join(kws[:5])}")
            lines.append("")

        if ev.get("bonuses"):
            lines.append("  加分项:")
            for b in ev["bonuses"]:
                lines.append(f"    +{b['bonus']} {b['reason']}")
            lines.append("")


def _generate_profile_markdown(data: dict[str, Any], pe: dict[str, Any]) -> str:
    lines: list[str] = []
    project = data["project"]
    lines.append("# 计算机项目多智能体审查报告（场景化评估）")
    lines.append("")
    lines.append("## 项目概览")
    lines.append("")
    lines.append(f"| 指标 | 值 |")
    lines.append(f"|------|-----|")
    lines.append(f"| 项目名称 | {project['name']} |")
    lines.append(f"| 代码总量 | {project['total_lines']:,} 行 |")
    lines.append(f"| 通用评分 | {data['composite_score']} / 100 ({data['composite_grade']}) |")
    lines.append("")

    classification = pe.get("classification")
    if classification:
        lines.append("## 项目类型识别")
        lines.append("")
        lines.append(f"- **主类型**: {classification['primary_label']}（置信度: {classification['confidence']:.0%}）")
        lines.append("")

    for section_title, section_key in [
        ("学科竞赛场景评估", "competition_evaluations"),
        ("毕业设计场景评估", "graduation_evaluations"),
        ("GitHub 场景评估", "github_evaluations"),
    ]:
        evals = pe.get(section_key, [])
        if not evals:
            continue
        lines.append(f"## {section_title}")
        lines.append("")
        for ev in evals:
            lines.append(f"### {ev['profile_name']}")
            lines.append("")
            lines.append(f"**最终评分: {ev['final_score']} / 100 ({ev['final_grade']})**")
            lines.append("")
            lines.append("| 维度 | 评分 | 权重 |")
            lines.append("|------|------|------|")
            for dim in ev["dimension_details"]:
                lines.append(f"| {dim['name']} | {dim['score']:.0f} | {dim['weight']:.0%} |")
            lines.append("")
    return "\n".join(lines)


# ============================================================
# 业务板块报告
# ============================================================

def generate_business_report(data: dict[str, Any], fmt: str = "text") -> str:
    """生成包含业务板块的综合报告."""
    if fmt == "json":
        return json.dumps(data, ensure_ascii=False, indent=2)

    if fmt == "markdown":
        return _generate_business_markdown(data)
    return _generate_business_text(data)


def _generate_business_text(data: dict[str, Any]) -> str:
    """生成业务板块文本报告."""
    project = data["project"]
    lines: list[str] = []
    lines.append("=" * 70)
    lines.append(f"  {BOLD}计算机项目多智能体审查报告（业务板块评估）{RESET}")
    lines.append("=" * 70)
    lines.append("")
    lines.append(f"  项目名称: {project['name']}")
    lines.append(f"  代码总量: {project['total_lines']:,} 行 | {project['total_files']} 个文件")
    lines.append("")

    lines.append("-" * 70)
    lines.append(f"  {BOLD}通用评分: {data['composite_score']} / 100  等级: {data['composite_grade']}{RESET}")
    lines.append("-" * 70)
    lines.append("")

    for r in data["results"]:
        lines.append(f"  {r['agent_label']}: {r['overall_score']:.1f} ({r['grade']})  {r['summary']}")
    lines.append("")

    # 竞赛赛道评估
    track_eval = data.get("track_evaluation")
    if track_eval:
        lines.append("=" * 70)
        lines.append(f"  {BOLD}竞赛赛道评估{RESET}")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  赛道: {track_eval['profile_name']}")
        lines.append(f"  最终评分: {track_eval['final_score']} ({track_eval['final_grade']})")
        lines.append(f"  加权分: {track_eval['weighted_score']} | 加分: +{track_eval['bonus_total']} | 扣分: {track_eval['penalty_total']}")
        lines.append("")
        lines.append("  维度评分:")
        for dim in track_eval["dimension_details"]:
            bar = "█" * int(dim["score"] / 10) + "░" * (10 - int(dim["score"] / 10))
            lines.append(f"    {dim['name']:16s} {bar} {dim['score']:.0f} (权重 {dim['weight']:.0%})")
        lines.append("")

        if track_eval.get("bonuses"):
            lines.append("  加分项:")
            for b in track_eval["bonuses"]:
                lines.append(f"    +{b['bonus']} {b['reason']}")
            lines.append("")

    # 毕设评估
    grad_eval = data.get("graduation_evaluation")
    if grad_eval:
        lines.append("=" * 70)
        lines.append(f"  {BOLD}毕业设计评估{RESET}")
        lines.append("=" * 70)
        lines.append("")
        gc = grad_eval.get("graduation_config", {})
        lines.append(f"  专业: {gc.get('major_name', '')} | 学校: {gc.get('school_name', '')} | 学位: {gc.get('degree_name', '')}")
        lines.append(f"  最终评分: {grad_eval['final_score']} ({grad_eval['final_grade']})")
        lines.append("")
        lines.append("  维度评分:")
        for dim in grad_eval["dimension_details"]:
            bar = "█" * int(dim["score"] / 10) + "░" * (10 - int(dim["score"] / 10))
            lines.append(f"    {dim['name']:16s} {bar} {dim['score']:.0f} (权重 {dim['weight']:.0%})")
        lines.append("")

    # 跨学校/跨学位对比
    grad_evals = data.get("graduation_evaluations", [])
    if grad_evals:
        lines.append("=" * 70)
        lines.append(f"  {BOLD}毕业设计对比评估{RESET}")
        lines.append("=" * 70)
        lines.append("")
        for ev in grad_evals:
            gc = ev.get("graduation_config", {})
            lines.append(f"  [{gc.get('school_name', '')} / {gc.get('degree_name', '')}] "
                         f"评分: {ev['final_score']} ({ev['final_grade']})")
            for dim in ev["dimension_details"]:
                lines.append(f"    {dim['name']}: {dim['score']:.0f}")
            lines.append("")

    # Star 预测
    star_pred = data.get("star_prediction")
    if star_pred:
        lines.append("=" * 70)
        lines.append(f"  {BOLD}GitHub Star 增长预测{RESET}")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  项目类型: {star_pred['project_type_label']}")
        lines.append(f"  增长模式: {star_pred['pattern_name']}")
        lines.append(f"  综合评分: {star_pred['score']} ({star_pred['grade']})")
        lines.append("")
        lines.append("  Star 预估:")
        for month, stars in sorted(star_pred.get("star_estimate", {}).items()):
            lo, hi = star_pred.get("star_range", {}).get(str(month), (0, 0))
            lines.append(f"    {month:2d}个月: ~{stars:,} Star (范围: {lo:,} - {hi:,})")
        lines.append("")

        if star_pred.get("strengths"):
            lines.append("  优势:")
            for s in star_pred["strengths"]:
                lines.append(f"    + {s}")
            lines.append("")

        if star_pred.get("weaknesses"):
            lines.append("  不足:")
            for w in star_pred["weaknesses"]:
                lines.append(f"    - {w}")
            lines.append("")

        if star_pred.get("suggestions"):
            lines.append("  建议:")
            for s in star_pred["suggestions"]:
                lines.append(f"    > {s}")
            lines.append("")

        if star_pred.get("action_items"):
            lines.append("  可执行行动:")
            for item in star_pred["action_items"]:
                lines.append(f"    [{item['priority']}] {item['action']} (预计: {item['effort']})")
                lines.append(f"        {item['detail']}")
            lines.append("")

    # Star 模式对比
    star_comp = data.get("star_pattern_comparison", [])
    if star_comp:
        lines.append("=" * 70)
        lines.append(f"  {BOLD}Star 增长模式对比 (不同项目类型){RESET}")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  {'类型':20s} {'匹配度':>8s} {'Star评分':>8s} {'综合':>8s} {'6月预估':>10s} {'等级':>4s}")
        lines.append("  " + "-" * 62)
        for item in star_comp:
            lines.append(f"  {item['project_label']:20s} {item['type_confidence']:>7.0%} "
                         f"{item['star_score']:>8.1f} {item['composite_score']:>8.1f} "
                         f"{item['star_estimate_6m']:>8,} {item['grade']:>4s}")
        lines.append("")

    return "\n".join(lines)


def _generate_business_markdown(data: dict[str, Any]) -> str:
    """生成业务板块 Markdown 报告."""
    project = data["project"]
    lines: list[str] = []
    lines.append("# 计算机项目多智能体审查报告（业务板块评估）")
    lines.append("")
    lines.append("## 项目概览")
    lines.append("")
    lines.append(f"| 指标 | 值 |")
    lines.append(f"|------|-----|")
    lines.append(f"| 项目名称 | {project['name']} |")
    lines.append(f"| 代码总量 | {project['total_lines']:,} 行 |")
    lines.append(f"| 通用评分 | {data['composite_score']} / 100 ({data['composite_grade']}) |")
    lines.append("")

    # 竞赛赛道
    track_eval = data.get("track_evaluation")
    if track_eval:
        lines.append("## 竞赛赛道评估")
        lines.append("")
        lines.append(f"**赛道**: {track_eval['profile_name']}")
        lines.append(f"**最终评分: {track_eval['final_score']} / 100 ({track_eval['final_grade']})**")
        lines.append("")
        lines.append("| 维度 | 评分 | 权重 |")
        lines.append("|------|------|------|")
        for dim in track_eval["dimension_details"]:
            lines.append(f"| {dim['name']} | {dim['score']:.0f} | {dim['weight']:.0%} |")
        lines.append("")

    # 毕设评估
    grad_eval = data.get("graduation_evaluation")
    if grad_eval:
        lines.append("## 毕业设计评估")
        lines.append("")
        gc = grad_eval.get("graduation_config", {})
        lines.append(f"- 专业: {gc.get('major_name', '')}")
        lines.append(f"- 学校: {gc.get('school_name', '')}")
        lines.append(f"- 学位: {gc.get('degree_name', '')}")
        lines.append(f"- **最终评分: {grad_eval['final_score']} / 100 ({grad_eval['final_grade']})**")
        lines.append("")
        lines.append("| 维度 | 评分 | 权重 |")
        lines.append("|------|------|------|")
        for dim in grad_eval["dimension_details"]:
            lines.append(f"| {dim['name']} | {dim['score']:.0f} | {dim['weight']:.0%} |")
        lines.append("")

    # 跨学校对比
    grad_evals = data.get("graduation_evaluations", [])
    if grad_evals:
        lines.append("## 毕业设计对比评估")
        lines.append("")
        lines.append("| 学校/学位 | 评分 | 等级 |")
        lines.append("|-----------|------|------|")
        for ev in grad_evals:
            gc2 = ev.get("graduation_config", {})
            lines.append(f"| {gc2.get('school_name', '')} / {gc2.get('degree_name', '')} | {ev['final_score']} | {ev['final_grade']} |")
        lines.append("")

    # Star 预测
    star_pred = data.get("star_prediction")
    if star_pred:
        lines.append("## GitHub Star 增长预测")
        lines.append("")
        lines.append(f"- 项目类型: {star_pred['project_type_label']}")
        lines.append(f"- 增长模式: {star_pred['pattern_name']}")
        lines.append(f"- **综合评分: {star_pred['score']} ({star_pred['grade']})**")
        lines.append("")
        lines.append("| 时间 | 预估 Star | 范围 |")
        lines.append("|------|-----------|------|")
        for month, stars in sorted(star_pred.get("star_estimate", {}).items()):
            lo, hi = star_pred.get("star_range", {}).get(str(month), (0, 0))
            lines.append(f"| {month} 个月 | ~{stars:,} | {lo:,} - {hi:,} |")
        lines.append("")

        if star_pred.get("action_items"):
            lines.append("### 可执行行动")
            lines.append("")
            lines.append("| 优先级 | 行动 | 预计时间 | 详情 |")
            lines.append("|--------|------|----------|------|")
            for item in star_pred["action_items"]:
                lines.append(f"| {item['priority']} | {item['action']} | {item['effort']} | {item['detail']} |")
            lines.append("")

    # Star 模式对比
    star_comp = data.get("star_pattern_comparison", [])
    if star_comp:
        lines.append("## Star 增长模式对比")
        lines.append("")
        lines.append("| 类型 | 匹配度 | Star评分 | 综合 | 6月预估 | 等级 |")
        lines.append("|------|--------|----------|------|---------|------|")
        for item in star_comp:
            lines.append(f"| {item['project_label']} | {item['type_confidence']:.0%} | "
                         f"{item['star_score']:.1f} | {item['composite_score']:.1f} | "
                         f"{item['star_estimate_6m']:,} | {item['grade']} |")
        lines.append("")

    return "\n".join(lines)