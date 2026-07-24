"""代码质量审查智能体 —— 评估代码结构、可读性、架构与工程实践."""

from project_review.core.agent import BaseAgent, AgentResult
from project_review.core.analyzer import ProjectMetadata


class CodeQualityAgent(BaseAgent):
    name = "code_quality"
    label = "代码质量审查"

    def analyze(self, meta: ProjectMetadata) -> AgentResult:
        score = 70.0
        strengths: list[str] = []
        weaknesses: list[str] = []
        suggestions: list[str] = []

        # 1. 代码规模评估
        if meta.total_lines > 5000:
            score += 8
            strengths.append(f"项目规模适中（{meta.total_lines:,} 行），有足够的代码量展示工程能力")
        elif meta.total_lines > 1000:
            score += 5
            strengths.append(f"项目有一定代码量（{meta.total_lines:,} 行）")
        else:
            score -= 5
            weaknesses.append(f"代码量较少（{meta.total_lines:,} 行），可能缺乏深度")
            suggestions.append("建议增加核心功能模块，提升代码规模到 2000 行以上")

        if meta.total_lines > 20000:
            score -= 3
            weaknesses.append(f"代码量过大（{meta.total_lines:,} 行），可能存在冗余或过度设计")
            suggestions.append("检查是否有可精简的重复代码或废弃模块")

        # 2. 语言多样性
        code_langs = {k: v for k, v in meta.languages.items()
                      if k not in ("Markdown", "JSON", "YAML", "Unknown")}
        if len(code_langs) >= 2:
            score += 5
            strengths.append(f"使用多种编程语言（{', '.join(code_langs.keys())}），展示技术广度")
        elif len(code_langs) == 0:
            score -= 8
            weaknesses.append("未检测到源代码文件")
            suggestions.append("确保项目包含实际的源代码文件")

        # 3. 文件结构评估
        if len(meta.top_dirs) >= 3:
            score += 5
            strengths.append(f"目录结构清晰（{len(meta.top_dirs)} 个顶层目录）")
        else:
            score -= 3
            weaknesses.append("目录结构过于扁平，缺少模块化组织")
            suggestions.append("建议按功能模块划分目录（如 src/, tests/, docs/）")

        # 4. 测试覆盖
        if meta.has_tests:
            score += 10
            strengths.append("包含测试代码，体现良好工程习惯")
        else:
            score -= 8
            weaknesses.append("缺少测试代码")
            suggestions.append("强烈建议添加单元测试，至少覆盖核心功能模块")

        # 5. 配置文件
        if meta.has_config:
            score += 5
            strengths.append("包含项目配置文件，便于构建和部署")
        else:
            score -= 3
            weaknesses.append("缺少构建或项目配置文件")
            suggestions.append("建议添加 pyproject.toml / package.json 等配置文件")

        # 6. CI/CD
        if meta.has_ci:
            score += 8
            strengths.append("配置了 CI/CD 流水线，体现持续集成意识")
        else:
            score -= 2
            weaknesses.append("缺少 CI/CD 配置")
            suggestions.append("建议添加 GitHub Actions 或类似 CI 配置")

        # 7. 文件复杂度评估
        high_complexity = sum(1 for f in meta.files
                              if f.complexity_hint in ("high", "very_high"))
        if high_complexity > 0:
            score -= min(high_complexity * 2, 10)
            weaknesses.append(f"有 {high_complexity} 个文件复杂度过高（>200行）")
            suggestions.append("建议拆分过大文件，保持单一职责原则")

        # 8. 文档
        if meta.has_docs:
            score += 5
            strengths.append("包含独立文档目录")
        if meta.has_readme:
            if meta.readme_quality_hint == "详细":
                score += 5
                strengths.append("README 文档详尽，有助于他人理解项目")
            else:
                score += 2
                weaknesses.append(f"README 文档{meta.readme_quality_hint}，建议补充使用说明、架构图等")
                suggestions.append("完善 README，包括：项目简介、安装步骤、使用示例、API 文档链接")
        else:
            score -= 10
            weaknesses.append("缺少 README.md 文件")
            suggestions.append("必须添加 README.md，这是开源项目的基本要求")

        # 9. License
        if meta.has_license:
            score += 5
            strengths.append("包含开源许可证")
        else:
            score -= 5
            weaknesses.append("缺少开源许可证文件")
            suggestions.append("添加 LICENSE 文件，推荐 MIT 或 Apache 2.0")

        # 10. .gitignore
        if meta.has_gitignore:
            score += 3
            strengths.append("配置了 .gitignore，避免提交无关文件")
        else:
            score -= 3
            weaknesses.append("缺少 .gitignore")
            suggestions.append("添加 .gitignore 文件，排除构建产物和依赖目录")

        # 生成总结
        if score >= 85:
            summary = "代码质量优秀，工程实践规范，具备专业水准"
        elif score >= 70:
            summary = "代码质量良好，但仍有改进空间"
        elif score >= 55:
            summary = "代码质量一般，建议加强工程化建设"
        else:
            summary = "代码质量较差，需要大幅改进工程实践"

        return self._make_result(
            score=score,
            summary=summary,
            strengths=strengths,
            weaknesses=weaknesses,
            suggestions=suggestions,
            details={
                "total_lines": meta.total_lines,
                "total_files": meta.total_files,
                "languages": meta.languages,
                "has_tests": meta.has_tests,
                "has_ci": meta.has_ci,
                "has_docs": meta.has_docs,
                "has_readme": meta.has_readme,
                "has_license": meta.has_license,
            },
        )