"""毕业设计适用性评估智能体 —— 评估项目是否适合作为毕业设计."""

from project_review.core.agent import BaseAgent, AgentResult
from project_review.core.analyzer import ProjectMetadata


class GraduationAgent(BaseAgent):
    name = "graduation"
    label = "毕业设计适用性"

    # 毕业论文评审标准
    THESIS_CRITERIA = {
        "创新性": {"weight": 0.25, "description": "是否有技术创新或方法创新"},
        "工作量": {"weight": 0.20, "description": "代码量、功能数量是否满足毕业要求"},
        "理论深度": {"weight": 0.15, "description": "是否有算法设计、数学模型、理论分析"},
        "工程实现": {"weight": 0.15, "description": "系统是否完整可运行，架构是否合理"},
        "实用价值": {"weight": 0.10, "description": "是否有实际应用场景或解决实际问题"},
        "文档规范": {"weight": 0.10, "description": "代码注释、文档、README 是否规范"},
        "可展示性": {"weight": 0.05, "description": "是否有可视化界面或演示效果"},
    }

    # 检测理论深度关键词
    THEORY_KEYWORDS = {
        "algorithm", "optimization", "complexity", "收敛", "证明", "theorem",
        "formula", "architecture", "design pattern", "methodology", "evaluation",
        "experiment", "comparison", "analysis", "metrics", "benchmark",
        "accuracy", "precision", "recall", "f1", "loss", "convergence",
        "ablation", "hyperparameter", "curriculum", "gradient",
    }

    def analyze(self, meta: ProjectMetadata) -> AgentResult:
        score = 55.0
        strengths: list[str] = []
        weaknesses: list[str] = []
        suggestions: list[str] = []

        all_text = " ".join(f.path.lower() for f in meta.files)
        all_text += " " + " ".join(d.lower() for d in meta.dependencies)

        # === 1. 创新性评估 (25%) ===
        innovation_score = 0
        tech_categories = self._detect_tech_categories(all_text)
        if len(tech_categories) >= 3:
            innovation_score += 8
            strengths.append(f"技术栈丰富（{', '.join(tech_categories)}），具备创新基础")
        elif len(tech_categories) >= 1:
            innovation_score += 4
        else:
            innovation_score -= 5
            weaknesses.append("技术栈单一，创新性不足")
            suggestions.append("引入至少一种前沿技术（如 AI、区块链、微服务）提升创新性")

        # AI/ML 加分
        if "AI/ML" in tech_categories:
            innovation_score += 10
            strengths.append("涉及 AI/ML 技术，这是当前毕设热点方向，答辩时有优势")

        # 理论深度检测
        theory_matches = [kw for kw in self.THEORY_KEYWORDS if kw in all_text]
        if len(theory_matches) >= 5:
            innovation_score += 8
            strengths.append(f"检测到理论分析相关关键词（{', '.join(theory_matches[:5])}），有理论深度")
        elif len(theory_matches) >= 2:
            innovation_score += 4
            strengths.append("有一定理论分析内容")
        else:
            innovation_score -= 3
            weaknesses.append("缺少理论分析，可能被答辩老师质疑深度")
            suggestions.append("增加算法复杂度分析、性能对比实验、数学模型等内容")

        score += innovation_score * 0.25 / 0.25  # 归一化

        # === 2. 工作量评估 (20%) ===
        workload_score = 0
        if meta.total_lines > 8000:
            workload_score += 15
            strengths.append(f"代码量充足（{meta.total_lines:,}行），远超本科毕设平均水平")
        elif meta.total_lines > 3000:
            workload_score += 10
            strengths.append(f"代码量适中（{meta.total_lines:,}行），满足本科毕设要求")
        elif meta.total_lines > 1000:
            workload_score += 5
            weaknesses.append(f"代码量偏少（{meta.total_lines:,}行），可能达不到毕设工作量要求")
            suggestions.append("建议将代码量提升到 3000 行以上")
        else:
            workload_score -= 5
            weaknesses.append(f"代码量严重不足（{meta.total_lines:,}行），无法满足毕设要求")
            suggestions.append("需要大幅扩充项目功能，至少达到 3000+ 行代码")

        if meta.git_commits > 50:
            workload_score += 5
            strengths.append(f"开发过程记录完整（{meta.git_commits} 次提交），便于导师追踪进度")
        elif meta.git_commits > 10:
            workload_score += 2
        else:
            weaknesses.append("Git 提交记录少，建议从项目初期就开始使用版本控制")

        # 文件数量
        if meta.total_files > 30:
            workload_score += 3
            strengths.append(f"文件数量多（{meta.total_files}），项目结构完整")
        if meta.total_files < 10:
            workload_score -= 3
            weaknesses.append("文件数量过少，项目结构简单")

        score += workload_score * 0.20 / 0.25

        # === 3. 工程实现评估 (15%) ===
        engineering_score = 0
        if meta.has_config:
            engineering_score += 5
            strengths.append("项目配置完善，可复现性强")
        if meta.has_tests:
            engineering_score += 5
            strengths.append("包含测试代码，体现工程素养")
        if meta.has_ci:
            engineering_score += 3
            strengths.append("CI/CD 配置加分")
        if meta.has_docs:
            engineering_score += 3
            strengths.append("包含文档，便于导师审阅")

        if len(meta.top_dirs) >= 4:
            engineering_score += 3
            strengths.append("目录结构清晰，架构合理")
        else:
            engineering_score -= 2
            weaknesses.append("目录结构简单，建议按模块组织代码")

        score += engineering_score * 0.15 / 0.25

        # === 4. 实用价值评估 (10%) ===
        if len(meta.dependencies) >= 5:
            score += 5
            strengths.append("依赖丰富，说明项目有实际应用场景")
        elif len(meta.dependencies) > 0:
            score += 2
        else:
            score -= 3
            weaknesses.append("缺少外部依赖，可能只是简单的练手项目")
            suggestions.append("引入实际的外部依赖，证明项目解决真实问题")

        # === 5. 文档规范 (10%) ===
        doc_score = 0
        if meta.has_readme and meta.readme_quality_hint == "详细":
            doc_score += 8
            strengths.append("README 文档详尽，可作为论文附录的基础")
        elif meta.has_readme:
            doc_score += 3
        else:
            doc_score -= 8
            weaknesses.append("缺少 README，毕设必须提供详细的项目说明文档")
            suggestions.append("毕设必须包含详细的 README：背景、技术方案、系统设计、运行说明")

        if meta.has_license:
            doc_score += 2
            strengths.append("有 License 文件")

        score += doc_score * 0.10 / 0.25

        # === 6. 可展示性 (5%) ===
        web_ui_techs = {"react", "vue", "angular", "html", "css", "streamlit", "gradio",
                        "flask", "django", "fastapi", "svelte", "next"}
        if any(t in all_text for t in web_ui_techs):
            score += 5
            strengths.append("有 Web/UI 界面，答辩时可现场演示，效果极佳")
        else:
            suggestions.append("建议添加简单的 Web 界面或 CLI 演示，提升答辩展示效果")

        # === 7. 毕设专属建议 ===
        suggestions.extend([
            "撰写论文时建议包含：研究背景、相关工作、系统设计、实验分析、总结展望",
            "准备答辩 PPT 时突出技术创新点和实验结果对比",
            "在论文中加入系统架构图、流程图、ER 图等可视化内容",
            "建议做竞品对比分析，体现研究的必要性",
            "代码仓库需要保持整洁，导师和答辩老师可能会查看",
        ])

        # 生成总结
        if score >= 85:
            summary = "非常适合作为毕业设计，创新性、工作量、工程实现均达到优秀水平"
        elif score >= 70:
            summary = "适合作为毕业设计，建议在理论深度上加强"
        elif score >= 55:
            summary = "基本满足毕业设计要求，但需要补充理论分析和文档"
        else:
            summary = "当前状态不适合作为毕业设计，需要在多个维度大幅提升"

        return self._make_result(
            score=score,
            summary=summary,
            strengths=strengths,
            weaknesses=weaknesses,
            suggestions=suggestions,
            details={
                "total_lines": meta.total_lines,
                "total_files": meta.total_files,
                "git_commits": meta.git_commits,
                "tech_categories": tech_categories,
                "theory_keywords_found": len(theory_matches),
                "has_readme": meta.has_readme,
                "has_tests": meta.has_tests,
            },
        )

    @staticmethod
    def _detect_tech_categories(text: str) -> list[str]:
        categories = []
        tech_map = {
            "AI/ML": {"tensorflow", "pytorch", "keras", "transformer", "neural", "gpt",
                      "llm", "scikit", "yolo", "detect", "classify", "predict"},
            "Web": {"react", "vue", "django", "flask", "fastapi", "spring", "node",
                    "express", "html", "css", "javascript", "typescript"},
            "数据库": {"sql", "mysql", "postgresql", "mongodb", "redis", "sqlite",
                       "elasticsearch", "database"},
            "系统/底层": {"rust", "c++", "os", "kernel", "driver", "compiler",
                          "assembly", "cuda", "gpu"},
            "大数据": {"spark", "hadoop", "kafka", "flink", "hive", "etl"},
            "安全": {"encrypt", "decrypt", "cipher", "vulnerability", "security", "auth"},
            "移动端": {"android", "ios", "flutter", "react native", "swift", "kotlin"},
        }
        for cat, keywords in tech_map.items():
            if any(kw in text for kw in keywords):
                categories.append(cat)
        return categories