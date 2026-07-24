# Project Review Multi-Agent

计算机项目多智能体审查系统 —— 从多个维度全方位评估你的计算机项目。

## 功能

5 个专业智能体并行审查，从不同角度给出评估和建议：

| 智能体 | 评估维度 |
|--------|----------|
| 代码质量审查 | 代码结构、工程实践、可维护性 |
| 学科竞赛竞争力 | 技术创新性、竞赛适用性、奖项潜力 |
| GitHub 个人品牌 | README质量、License、项目专业度 |
| Star 潜力预测 | 传播性、高star品类匹配、star数预测 |
| 毕业设计适用性 | 创新性、工作量、理论深度、答辩优势 |

## 安装

```bash
cd project-review-multiagent
pip install -e .
```

## 使用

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

## 项目结构

```
project-review-multiagent/
├── project_review/
│   ├── core/
│   │   ├── agent.py          # 智能体基类
│   │   ├── analyzer.py       # 项目扫描分析器
│   │   └── scheduler.py      # 多智能体调度器
│   ├── agents/
│   │   ├── code_quality.py   # 代码质量审查
│   │   ├── competition.py    # 学科竞赛竞争力
│   │   ├── github_brand.py   # GitHub个人品牌
│   │   ├── star_potential.py # Star潜力预测
│   │   └── graduation.py     # 毕业设计适用性
│   ├── reporter.py           # 报告生成器
│   └── cli.py                # CLI入口
├── examples/
│   └── sample_project/       # 示例项目
└── pyproject.toml
```

## 评分等级

| 等级 | 分数 | 含义 |
|------|------|------|
| S | 90-100 | 卓越，各方面表现优异 |
| A | 80-89 | 优秀，有少量改进空间 |
| B | 65-79 | 良好，有明确改进方向 |
| C | 50-64 | 一般，需要系统性提升 |
| D | 0-49 | 较差，需要全面改进 |

## License

MIT