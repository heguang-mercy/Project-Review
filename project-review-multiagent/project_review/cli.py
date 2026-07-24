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
)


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
        """,
    )
    parser.add_argument(
        "project_path",
        help="要审查的项目路径",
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

    args = parser.parse_args()

    # 验证项目路径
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
    print(f"正在审查项目: {project_path}")
    print(f"已启用智能体: {', '.join(a.label for a in agents)}")
    print()

    scheduler = MultiAgentScheduler(agents)
    data = scheduler.run(project_path)

    # 生成报告
    format_map = {
        "text": generate_text_report,
        "json": generate_json_report,
        "markdown": generate_markdown_report,
    }
    report = format_map[args.format](data)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"报告已保存到: {args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()