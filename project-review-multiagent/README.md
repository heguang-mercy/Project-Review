# Project Review Multi-Agent

[![CI](https://github.com/heguang-mercy/Project-Review/actions/workflows/ci.yml/badge.svg)](https://github.com/heguang-mercy/Project-Review/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Code Style](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

计算机项目多智能体审查系统 —— 从多个维度全方位评估你的计算机项目。

## 架构

```
                         ┌──────────────────────────────┐
                         │        CLI / Web UI          │
                         └─────────────┬────────────────┘
                                       │
                         ┌─────────────▼────────────────┐
                         │     MultiAgentScheduler      │
                         │  ┌───────────────────────┐   │
                         │  │   Project Analyzer    │   │
                         │  │ (代码量/语言/依赖/结构) │   │
                         │  └───────────┬───────────┘   │
                         │              │               │
                         │     ┌────────┼────────┐      │
                         │     ▼        ▼        ▼      │
                         │  ┌─────┐┌─────┐┌─────┐      │
                         │  │Agent││Agent││Agent│ ...   │
                         │  │  1  ││  2  ││  3  │      │
                         │  └──┬──┘└──┬──┘└──┬──┘      │
                         │     └───────┼───────┘        │
                         │             │                 │
                         │  ┌──────────▼──────────┐     │
                         │  │   Debate Protocol    │     │
                         │  │ Critic→Defender→Judge│     │
                         │  └──────────┬──────────┘     │
                         └─────────────┼────────────────┘
                                       │
                         ┌─────────────▼────────────────┐
                         │      Report Generator        │
                         │  (Text / JSON / Markdown)    │
                         └──────────────────────────────┘
```

## 功能

5 个专业智能体并行审查，从不同角度给出评估和建议：

| 智能体 | 评估维度 | 典型问题 |
|--------|----------|----------|
| 代码质量审查 | 代码结构、工程实践、可维护性 | 代码量是否合理？目录结构是否清晰？ |
| 学科竞赛竞争力 | 技术创新性、竞赛适用性、奖项潜力 | 是否使用了热点技术？参赛方向是什么？ |
| GitHub 个人品牌 | README质量、License、项目专业度 | 放在GitHub上是加分还是扣分？ |
| Star 潜力预测 | 传播性、高star品类匹配、star数预测 | 能获得多少star？如何推广？ |
| 毕业设计适用性 | 创新性、工作量、理论深度、答辩优势 | 是否满足毕设要求？答辩如何准备？ |

## 快速开始

### 安装

```bash
git clone https://github.com/heguang-mercy/Project-Review.git
cd Project-Review
pip install -e .
```

### 使用

```bash
# 审查项目
project-review ./my-project

# 输出 JSON 格式
project-review ./my-project --format json

# 输出 Markdown 报告
project-review ./my-project --format markdown --output report.md

# 只运行部分智能体
project-review ./my-project --agents code_quality,competition

# 审查示例项目
project-review ./examples/sample_project
```

### 自审查

```bash
# 审查系统自身
project-review .
```

## 项目结构

```
project-review-multiagent/
├── project_review/
│   ├── core/
│   │   ├── agent.py          # 智能体基类 (BaseAgent + LLMBaseAgent)
│   │   ├── analyzer.py       # 项目扫描分析器
│   │   ├── scheduler.py      # 多智能体调度器
│   │   ├── llm_client.py     # LLM 客户端 (OpenAI 兼容)
│   │   ├── prompts.py        # 提示词模板 (9 个场景)
│   │   └── debate.py         # 辩论协议 (Critic→Defender→Judge)
│   ├── agents/
│   │   ├── code_quality.py   # 代码质量审查
│   │   ├── competition.py    # 学科竞赛竞争力
│   │   ├── github_brand.py   # GitHub 个人品牌
│   │   ├── star_potential.py # Star 潜力预测
│   │   └── graduation.py     # 毕业设计适用性
│   ├── reporter.py           # 报告生成器 (Text/JSON/Markdown)
│   └── cli.py                # CLI 入口
├── examples/
│   └── sample_project/       # 示例项目 (ML模型)
├── .github/workflows/ci.yml  # CI/CD 配置
├── pyproject.toml
├── LICENSE
└── .gitignore
```

## 评分等级

| 等级 | 分数 | 含义 |
|------|------|------|
| S | 90-100 | 卓越，各方面表现优异 |
| A | 80-89 | 优秀，有少量改进空间 |
| B | 65-79 | 良好，有明确改进方向 |
| C | 50-64 | 一般，需要系统性提升 |
| D | 0-49 | 较差，需要全面改进 |

## 技术栈

- **Python 3.9+** — 核心语言
- **OpenAI API** — LLM 驱动分析 (可选)
- **Streamlit** — Web 界面 (计划中)
- **GitHub Actions** — CI/CD

## License

MIT — 详见 [LICENSE](LICENSE) 文件。