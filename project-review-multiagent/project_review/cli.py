"""CLI 入口 —— 命令行工具."""

import argparse
import sys
import os

from project_review.core.scheduler import MultiAgentScheduler
from project_review.agents import DEFAULT_AGENTS
from project_review.reporter import (
    generate_text_report,
    generate_json_report,
    generate_markdown_report,
    generate_profile_report,
    generate_business_report,
)
from project_review.profiles import list_profiles, list_categories, get_profile


def main():
    parser = argparse.ArgumentParser(
        prog="project-review",
        description="计算机项目多智能体审查系统 —— 从竞赛、GitHub、Star潜力、毕设等维度评估项目",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  project-review ./my-project
  project-review ./my-project --format json
  project-review ./my-project --format markdown --output report.md
  project-review ./my-project --agents code_quality,competition
  project-review ./my-project --profile competition/computer_design
  project-review ./my-project --track competition/computer_design/ai
  project-review ./my-project --auto-profile
  project-review ./my-project --graduation --major cs --school 985 --degree bachelor
  project-review ./my-project --star-predict
  project-review --list-profiles
  project-review --list-profiles --category competition
  project-review --list-tracks
  project-review --list-tracks --competition competition/computer_design
        """,
    )
    parser.add_argument(
        "project_path", nargs="?",
        help="要审查的项目路径（--list-profiles / --list-tracks 时可选）",
    )
    parser.add_argument(
        "--format", "-f",
        choices=["text", "json", "markdown"],
        default="text",
        help="输出格式 (默认: text)",
    )
    parser.add_argument(
        "--output", "-o",
        help="输出到文件（默认输出到终端）",
    )
    parser.add_argument(
        "--agents",
        help="指定要运行的智能体（逗号分隔），默认运行全部。可选: code_quality,competition,github_brand,star_potential,graduation",
    )
    # 场景化评估
    parser.add_argument(
        "--profile", "-p",
        help="使用指定场景配置评估（如 competition/computer_design）",
    )
    parser.add_argument(
        "--auto-profile", action="store_true",
        help="自动检测项目类型并使用最佳场景评估",
    )
    # 竞赛赛道
    parser.add_argument(
        "--track", "-t",
        help="使用指定竞赛赛道评估（如 competition/computer_design/ai）",
    )
    parser.add_argument(
        "--list-tracks", action="store_true",
        help="列出所有可用竞赛赛道",
    )
    parser.add_argument(
        "--competition",
        help="按竞赛筛选赛道 (用于 --list-tracks)",
    )
    # 毕设适配
    parser.add_argument(
        "--graduation", action="store_true",
        help="使用毕设适配模式评估",
    )
    parser.add_argument(
        "--major", choices=["cs", "se", "ai", "ds", "cybersec"],
        default="cs",
        help="专业方向 (默认: cs)",
    )
    parser.add_argument(
        "--school", choices=["985", "211", "general"],
        default="general",
        help="学校层次 (默认: general)",
    )
    parser.add_argument(
        "--degree", choices=["bachelor", "master", "doctor"],
        default="bachelor",
        help="学位级别 (默认: bachelor)",
    )
    parser.add_argument(
        "--cross-school", action="store_true",
        help="跨学校层次对比评估",
    )
    parser.add_argument(
        "--cross-degree", action="store_true",
        help="跨学位级别对比评估",
    )
    # Star 预测
    parser.add_argument(
        "--star-predict", action="store_true",
        help="预测 GitHub Star 增长潜力",
    )
    # 列表
    parser.add_argument(
        "--list-profiles", action="store_true",
        help="列出所有可用场景配置",
    )
    parser.add_argument(
        "--category", "-c",
        choices=["competition", "graduation", "github"],
        help="按类别筛选场景 (用于 --list-profiles)",
    )

    args = parser.parse_args()

    # --list-tracks 模式
    if args.list_tracks:
        _list_tracks_command(args.competition)
        return

    # --list-profiles 模式
    if args.list_profiles:
        _list_profiles_command(args.category)
        return

    # 验证项目路径
    if not args.project_path:
        print("错误: 请指定项目路径", file=sys.stderr)
        sys.exit(1)
    project_path = os.path.abspath(args.project_path)
    if not os.path.isdir(project_path):
        print(f"错误: 路径不存在或不是目录: {project_path}", file=sys.stderr)
        sys.exit(1)

    # 选择智能体
    if args.agents:
        agent_names = set(args.agents.split(","))
        all_agents = {a.name: a for a in DEFAULT_AGENTS}
        agents = [all_agents[n] for n in agent_names if n in all_agents]
        if not agents:
            print(f"错误: 未找到指定的智能体，可用: {', '.join(all_agents.keys())}", file=sys.stderr)
            sys.exit(1)
    else:
        agents = DEFAULT_AGENTS

    # 创建调度器并运行
    print(f"正在审查项目: {project_path}", file=sys.stderr)
    print(f"已启用智能体: {', '.join(a.label for a in agents)}", file=sys.stderr)

    scheduler = MultiAgentScheduler(agents)
    data = scheduler.run(project_path)

    # 构建 agent_results
    from project_review.core.analyzer import analyze_project
    from project_review.core.agent import AgentResult
    meta = analyze_project(project_path)
    agent_results = [
        AgentResult(
            agent_name=r["agent_name"], agent_label=r["agent_label"],
            overall_score=r["overall_score"], grade=r["grade"],
            summary=r["summary"], strengths=r.get("strengths", []),
            weaknesses=r.get("weaknesses", []), suggestions=r.get("suggestions", []),
            details=r.get("details", {}),
        )
        for r in data["results"]
    ]

    has_business = False

    # 竞赛赛道评估
    if args.track:
        from project_review.profiles.competition_tracks import evaluate_with_track, get_track
        track = get_track(args.track)
        if track is None:
            print(f"错误: 未知赛道 '{args.track}'，使用 --list-tracks 查看可用赛道", file=sys.stderr)
            sys.exit(1)
        print(f"使用赛道: {track.name}", file=sys.stderr)
        data["track_evaluation"] = evaluate_with_track(meta, agent_results, args.track)
        has_business = True

    # 场景化评估
    if args.auto_profile or args.profile:
        from project_review.profiles.evaluator import evaluate_with_profile, auto_evaluate

        if args.auto_profile:
            print("正在自动检测项目类型...", file=sys.stderr)
            profile_data = auto_evaluate(meta, agent_results)
            data["profile_evaluation"] = profile_data
        elif args.profile:
            profile = get_profile(args.profile)
            if profile is None:
                print(f"错误: 未知场景 '{args.profile}'，使用 --list-profiles 查看可用场景", file=sys.stderr)
                sys.exit(1)
            print(f"使用场景: {profile.name}", file=sys.stderr)
            profile_data = evaluate_with_profile(meta, agent_results, args.profile)
            data["profile_evaluation"] = profile_data
        has_business = True

    # 毕设适配评估
    if args.graduation or args.cross_school or args.cross_degree:
        from project_review.profiles.graduation_adapter import (
            evaluate_graduation, cross_evaluate_graduation, cross_evaluate_degree,
        )

        if args.cross_school:
            print(f"跨学校层次对比评估 (专业: {args.major}, 学位: {args.degree})", file=sys.stderr)
            data["graduation_evaluations"] = cross_evaluate_graduation(
                meta, agent_results, args.major, args.degree,
            )
        elif args.cross_degree:
            print(f"跨学位级别对比评估 (专业: {args.major}, 学校: {args.school})", file=sys.stderr)
            data["graduation_evaluations"] = cross_evaluate_degree(
                meta, agent_results, args.major, args.school,
            )
        else:
            print(f"毕设适配评估 (专业: {args.major}, 学校: {args.school}, 学位: {args.degree})", file=sys.stderr)
            data["graduation_evaluation"] = evaluate_graduation(
                meta, agent_results, args.major, args.school, args.degree,
            )
        has_business = True

    # Star 预测
    if args.star_predict:
        from project_review.profiles.star_predictor import predict_star_potential, compare_star_patterns
        print("正在预测 Star 增长潜力...", file=sys.stderr)
        pred = predict_star_potential(meta)
        data["star_prediction"] = {
            "project_type": pred.project_type,
            "project_type_label": pred.project_type_label,
            "pattern_name": pred.pattern.pattern_name,
            "pattern_description": pred.pattern.description,
            "score": pred.score,
            "grade": pred.grade,
            "star_estimate": pred.star_estimate,
            "star_range": {str(k): v for k, v in pred.star_range.items()},
            "strengths": pred.strengths,
            "weaknesses": pred.weaknesses,
            "suggestions": pred.suggestions,
            "action_items": pred.action_items,
        }
        data["star_pattern_comparison"] = compare_star_patterns(meta)
        has_business = True

    print()

    # 生成报告
    if has_business:
        report = generate_business_report(data, args.format)
    elif data.get("profile_evaluation"):
        report = generate_profile_report(data, args.format)
    else:
        format_map = {
            "text": generate_text_report,
            "json": generate_json_report,
            "markdown": generate_markdown_report,
        }
        report = format_map[args.format](data)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"报告已保存到: {args.output}", file=sys.stderr)
    else:
        print(report)


def _list_tracks_command(competition_id: str | None = None):
    """列出所有可用赛道."""
    from project_review.profiles.competition_tracks import list_tracks, get_competition_track_map, ALL_TRACKS

    if competition_id:
        tracks = list_tracks(competition_id)
        competition_map = {competition_id: tracks}
    else:
        competition_map = get_competition_track_map()

    for comp_id, tracks in competition_map.items():
        base = get_profile(comp_id)
        comp_name = base.name if base else comp_id
        print(f"\n{'='*60}")
        print(f"  {comp_name} ({len(tracks)} 个赛道)")
        print(f"{'='*60}")
        for t in tracks:
            print(f"\n  [{t.track_id}]")
            print(f"  名称: {t.name}")
            print(f"  描述: {t.description}")
            if t.dimension_overrides:
                print(f"  权重覆盖: {', '.join(f'{k}={v:.0%}' for k, v in t.dimension_overrides.items())}")
            if t.extra_dimensions:
                print(f"  额外维度: {', '.join(d.name for d in t.extra_dimensions)}")
    print(f"\n共 {len(ALL_TRACKS)} 个赛道\n")


def _list_profiles_command(category: str | None = None):
    """列出所有可用场景."""
    profiles = list_profiles(category)
    categories = list_categories() if not category else [category]

    for cat in categories:
        cat_profiles = [p for p in profiles if p.category == cat]
        if not cat_profiles:
            continue
        cat_labels = {"competition": "学科竞赛", "graduation": "毕业设计", "github": "GitHub 项目"}
        print(f"\n{'='*60}")
        print(f"  {cat_labels.get(cat, cat)}")
        print(f"{'='*60}")
        for p in cat_profiles:
            print(f"\n  [{p.profile_id}]")
            print(f"  名称: {p.name}")
            print(f"  描述: {p.description}")
            print(f"  维度: {len(p.dimensions)} 个")
            for dim in p.dimensions:
                print(f"    - {dim.name} (权重: {dim.weight:.0%})")
    print()


if __name__ == "__main__":
    main()