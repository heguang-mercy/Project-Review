"""Star 潜力预测智能体 —— 预测项目在 GitHub 上获得高 star 数的可能性."""

from project_review.core.agent import BaseAgent, AgentResult
from project_review.core.analyzer import ProjectMetadata


class StarPotentialAgent(BaseAgent):
    name = "star_potential"
    label = "Star 潜力预测"

    # 高 star 项目特征（基于对 GitHub 热门项目的分析）
    HIGH_STAR_SIGNALS = {
        "工具类/开发者工具": {
            "keywords": {"cli", "tool", "util", "helper", "generator", "scaffold", "boilerplate",
                         "devtools", "debug", "profiler", "linter", "formatter", "plugin"},
            "weight": 0.25,
            "description": "开发者工具是 GitHub 上最容易获得高 star 的品类",
        },
        "框架/库": {
            "keywords": {"framework", "library", "sdk", "api", "middleware", "hook", "component",
                         "wrapper", "binding", "adapter"},
            "weight": 0.20,
            "description": "优秀的框架和库自带传播效应",
        },
        "AI/ML 应用": {
            "keywords": {"gpt", "llm", "chatgpt", "openai", "langchain", "agent", "rag",
                         "stable-diffusion", "midjourney", "copilot", "prompt", "embedding"},
            "weight": 0.25,
            "description": "AI 相关项目是当前 GitHub 流量密码",
        },
        "可视化/UI": {
            "keywords": {"dashboard", "visualization", "chart", "plot", "graph", "ui",
                         "animation", "theme", "design", "icon", "component-lib"},
            "weight": 0.15,
            "description": "可视化项目有天然传播优势",
        },
        "教程/资源": {
            "keywords": {"awesome", "tutorial", "guide", "cheatsheet", "interview",
                         "handbook", "roadmap", "best-practice", "example"},
            "weight": 0.10,
            "description": "知识资源类项目容易获得收藏和传播",
        },
        "性能/效率": {
            "keywords": {"fast", "benchmark", "performance", "optimized", "lightweight",
                         "minimal", "zero-dependency", "blazing"},
            "weight": 0.05,
            "description": "性能优化是开发者永恒的关注点",
        },
    }

    VIRALITY_FACTORS = {
        "emoji/中文 README": 3,
        "demo/gif/截图": 5,
        "英文 README": 8,
        "有趣/幽默": 4,
        "解决痛点": 10,
        "简单易用": 7,
        "详尽文档": 6,
        "活跃社区": 5,
        "定期更新": 4,
        "对比竞品": 3,
    }

    def analyze(self, meta: ProjectMetadata) -> AgentResult:
        score = 40.0
        strengths: list[str] = []
        weaknesses: list[str] = []
        suggestions: list[str] = []

        # 收集所有文本用于关键词匹配
        all_text = " ".join(f.path.lower() for f in meta.files)
        all_text += " " + " ".join(d.lower() for d in meta.dependencies)
        all_text += " " + meta.name.lower()

        # 1. 匹配高 star 品类
        matched_categories: list[str] = []
        for category, info in self.HIGH_STAR_SIGNALS.items():
            if any(kw in all_text for kw in info["keywords"]):
                matched_categories.append(category)
                score += info["weight"] * 30  # 权重映射到分数

        if matched_categories:
            strengths.append(f"匹配高 star 品类：{', '.join(matched_categories)}")
        else:
            score -= 5
            weaknesses.append("未匹配到 GitHub 高 star 品类的典型特征")
            suggestions.append("考虑将项目定位向开发者工具、AI 应用或框架方向靠拢")

        # 2. 传播性评估
        if meta.has_readme and meta.readme_lines > 100:
            score += 8
            strengths.append("README 详尽，是高 star 项目的基础")
        elif meta.has_readme:
            score += 3
        else:
            score -= 10
            weaknesses.append("缺少 README，无法吸引潜在用户")

        # 3. 英文文档（国际化）
        # 检查 README 中是否有英文
        if meta.has_readme:
            readme_path = f"{meta.root_path}/README.md"
            try:
                with open(readme_path, "r") as f:
                    readme_content = f.read()
                # 简单检测：英文占比
                import re
                english_chars = len(re.findall(r'[a-zA-Z]', readme_content))
                total_chars = len(readme_content.replace(" ", "").replace("\n", ""))
                if total_chars > 0 and english_chars / total_chars > 0.5:
                    score += 8
                    strengths.append("README 使用英文编写，具有国际化潜力")
                elif english_chars / total_chars > 0.2:
                    score += 3
                    suggestions.append("建议将 README 翻译为英文或双语，扩大受众范围")
                else:
                    suggestions.append("建议提供英文版 README，中文项目也可以有国际影响力")
            except Exception:
                pass

        # 4. 项目规模
        if meta.total_lines > 5000:
            score += 5
            strengths.append("项目规模大，内容丰富")
        elif meta.total_lines < 1000:
            score -= 5
            weaknesses.append("代码量少，难以支撑高 star 项目的内容深度")
            suggestions.append("高 star 项目通常有足够的代码量和功能深度")

        # 5. 测试与质量
        if meta.has_tests:
            score += 5
            strengths.append("有测试代码，增强用户信任")
        if meta.has_ci:
            score += 5
            strengths.append("CI 配置增加项目可信度")

        # 6. License
        if meta.has_license:
            score += 5
            strengths.append("有开源许可证，消除使用顾虑")
        else:
            score -= 5
            weaknesses.append("缺少 License，阻碍项目传播")
            suggestions.append("添加 License 是项目能被广泛使用的前提")

        # 7. 名称分析
        name_lower = meta.name.lower()
        if any(kw in name_lower for kw in ["awesome", "cool", "best", "simple", "easy", "fast"]):
            score += 3
            strengths.append("项目名称具有传播性")
        if len(meta.name) > 30:
            score -= 2
            weaknesses.append("项目名称过长，不利于记忆和搜索")

        # 8. 传播策略建议
        star_prediction = self._predict_star_range(score, meta)
        suggestions.extend([
            "在 Reddit r/programming、Hacker News、V2EX 等社区分享项目",
            "制作项目演示视频或 GIF 放在 README 顶部",
            "撰写技术博客介绍项目设计思路和解决的问题",
            "在 Twitter/X 上 @ 相关技术大 V 获取曝光",
            "参与 GitHub Trending 需要短时间内获得大量 star",
            "考虑在 Product Hunt 上发布",
        ])

        if score >= 80:
            summary = f"高 star 潜力极大，{star_prediction}"
        elif score >= 65:
            summary = f"有一定 star 潜力，{star_prediction}"
        elif score >= 50:
            summary = f"star 潜力一般，{star_prediction}"
        else:
            summary = f"目前 star 潜力较低，{star_prediction}"

        return self._make_result(
            score=score,
            summary=summary,
            strengths=strengths,
            weaknesses=weaknesses,
            suggestions=suggestions,
            details={
                "matched_categories": matched_categories,
                "star_prediction": star_prediction,
                "total_lines": meta.total_lines,
                "has_readme": meta.has_readme,
                "has_license": meta.has_license,
            },
        )

    @staticmethod
    def _predict_star_range(score: float, meta: ProjectMetadata) -> str:
        """预测 star 数范围."""
        if score >= 85:
            return "预计可获得 500-5,000+ stars（需配合推广）"
        if score >= 70:
            return "预计可获得 100-1,000 stars"
        if score >= 60:
            return "预计可获得 20-200 stars"
        if score >= 50:
            return "预计可获得 10-50 stars"
        return "预计少于 10 stars，建议先完善项目基础"