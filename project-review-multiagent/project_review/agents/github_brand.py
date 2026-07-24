"""GitHub 个人品牌评估智能体 —— 评估项目放在 GitHub 上的加分/扣分效应."""

from project_review.core.agent import BaseAgent, AgentResult
from project_review.core.analyzer import ProjectMetadata


class GitHubBrandAgent(BaseAgent):
    name = "github_brand"
    label = "GitHub 个人品牌"

    def analyze(self, meta: ProjectMetadata) -> AgentResult:
        score = 60.0
        strengths: list[str] = []
        weaknesses: list[str] = []
        suggestions: list[str] = []

        # 1. README 质量（权重最高）
        if meta.has_readme:
            if meta.readme_quality_hint == "详细":
                score += 20
                strengths.append("README 文档详尽，这是 GitHub 项目最重要的门面")
            elif meta.readme_quality_hint == "一般":
                score += 10
                weaknesses.append("README 文档内容一般，未能充分展示项目亮点")
                suggestions.append("完善 README：添加项目截图/GIF、安装指南、API 文档、贡献指南")
            else:
                score += 3
                weaknesses.append("README 过于简陋，访客无法快速了解项目价值")
                suggestions.append("扩充 README 到至少 30 行，包含项目介绍、安装、使用示例")
        else:
            score -= 25
            weaknesses.append("缺少 README.md，这是 GitHub 项目的大忌")
            suggestions.append("立即添加 README.md，这是 GitHub 项目最基本的要求")

        # 2. License
        if meta.has_license:
            score += 10
            strengths.append("包含开源许可证，便于他人放心使用和贡献")
        else:
            score -= 10
            weaknesses.append("缺少 License，其他开发者不敢使用或贡献代码")
            suggestions.append("添加 LICENSE 文件，推荐 MIT 或 Apache 2.0")

        # 3. 项目名称与描述
        name_quality = self._evaluate_name(meta.name)
        if name_quality == "good":
            score += 5
            strengths.append(f"项目名称「{meta.name}」简洁清晰，易于记忆和搜索")
        elif name_quality == "ok":
            score += 2
        else:
            score -= 3
            weaknesses.append(f"项目名称「{meta.name}」不够直观，建议优化")
            suggestions.append("建议使用清晰描述项目功能的英文名称，如 'awesome-xxx' 或 'xxx-tool'")

        # 4. 代码规范
        if meta.has_config:
            score += 5
            strengths.append("包含项目配置文件，便于他人快速上手")
        if meta.has_gitignore:
            score += 5
            strengths.append("配置了 .gitignore，避免仓库污染")

        # 5. 测试与 CI
        if meta.has_tests:
            score += 8
            strengths.append("包含测试代码，展现专业开发素养")
        else:
            score -= 5
            weaknesses.append("缺少测试，可能让潜在用户质疑代码可靠性")
            suggestions.append("添加测试代码，有测试的 GitHub 项目更受信任")

        if meta.has_ci:
            score += 8
            strengths.append("CI/CD 徽章是 GitHub 项目的信任标志")
        else:
            score -= 3
            weaknesses.append("缺少 CI 配置，建议添加 GitHub Actions")
            suggestions.append("添加 GitHub Actions 实现自动测试和构建，为 README 添加 CI 徽章")

        # 6. 文档
        if meta.has_docs:
            score += 5
            strengths.append("包含独立文档，提升项目专业度")
        else:
            suggestions.append("考虑添加 docs/ 目录或使用 GitHub Wiki 提供详细文档")

        # 7. 代码规模
        if meta.total_lines > 3000:
            score += 5
            strengths.append(f"代码量适中（{meta.total_lines:,}行），展示技术深度")
        elif meta.total_lines < 500:
            score -= 5
            weaknesses.append("代码量太少，可能被视为练手项目")
            suggestions.append("扩充项目功能，增加代码量到至少 1000 行")

        # 8. 技术新颖性
        code_langs = {k: v for k, v in meta.languages.items()
                      if k not in ("Markdown", "JSON", "YAML", "Unknown")}
        if len(code_langs) >= 2:
            score += 3
            strengths.append("多语言项目更吸引眼球")

        # 9. 提交历史
        if meta.git_commits > 100:
            score += 5
            strengths.append(f"提交历史丰富（{meta.git_commits} 次），展示持续维护")
        elif meta.git_commits > 20:
            score += 2
        else:
            score -= 3
            weaknesses.append("提交次数少，可能给人「一次性提交」的感觉")
            suggestions.append("保持有规律的 Git 提交，展示持续开发过程")

        # 10. GitHub 特有优化建议
        suggestions.extend([
            "为项目添加 GitHub Topics 标签，提高搜索曝光",
            "设置 GitHub Pages 展示项目 Demo 或文档",
            "在 README 中使用 Shields.io 徽章展示技术栈、版本、测试状态",
            "定期发布 Release，使用语义化版本号",
        ])

        # 生成总结
        if score >= 85:
            summary = "放在 GitHub 上会显著加分，项目专业度极高，是高 star 潜力股"
        elif score >= 70:
            summary = "放在 GitHub 上有加分效应，但还有一些细节需要打磨"
        elif score >= 55:
            summary = "目前放在 GitHub 上不会加分也不会扣分，缺少亮点"
        else:
            summary = "当前状态放在 GitHub 上可能扣分，建议先完善项目基础再做展示"

        return self._make_result(
            score=score,
            summary=summary,
            strengths=strengths,
            weaknesses=weaknesses,
            suggestions=suggestions,
            details={
                "has_readme": meta.has_readme,
                "readme_quality": meta.readme_quality_hint,
                "has_license": meta.has_license,
                "has_tests": meta.has_tests,
                "has_ci": meta.has_ci,
                "git_commits": meta.git_commits,
                "name_quality": name_quality,
            },
        )

    @staticmethod
    def _evaluate_name(name: str) -> str:
        """评估项目名称质量."""
        if len(name) < 3:
            return "bad"
        if len(name) > 40:
            return "bad"
        # 检查是否包含常见好命名模式
        good_patterns = ["-", "_", "app", "tool", "lib", "framework", "awesome", "cool"]
        if any(pattern in name.lower() for pattern in good_patterns):
            return "good"
        if all(c.isalpha() or c in "-_" for c in name):
            return "good"
        return "ok"