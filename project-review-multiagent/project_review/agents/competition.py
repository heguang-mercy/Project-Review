"""学科竞赛竞争力评估智能体 —— 评估项目在计算机竞赛中的竞争力."""

from project_review.core.agent import BaseAgent, AgentResult
from project_review.core.analyzer import ProjectMetadata


class CompetitionAgent(BaseAgent):
    name = "competition"
    label = "学科竞赛竞争力"

    # 竞赛相关技术栈关键词
    COMPETITION_TECH = {
        "AI/ML": {"tensorflow", "pytorch", "keras", "scikit", "transformer", "gpt", "llm",
                   "neural", "cnn", "rnn", "lstm", "bert", "yolo", "detect", "segment",
                   "diffusion", "gan", "reinforcement", "rl_"},
        "大数据": {"spark", "hadoop", "flink", "kafka", "hive", "presto", "clickhouse",
                   "elasticsearch", "dataset", "etl", "pipeline"},
        "Web/全栈": {"react", "vue", "angular", "next.js", "nuxt", "svelte", "django",
                      "flask", "fastapi", "spring", "gin", "echo", "node", "express",
                      "graphql", "rest", "websocket"},
        "系统/底层": {"rust", "c++", "cuda", "gpu", "assembly", "os", "kernel", "driver",
                       "compiler", "jit", "vm", "container", "docker", "kubernetes"},
        "安全": {"encrypt", "decrypt", "cipher", "vulnerability", "exploit", "penetration",
                  "fuzz", "reverse", "malware", "blockchain", "smart contract"},
        "IoT/嵌入式": {"arduino", "raspberry", "esp32", "stm32", "sensor", "mqtt",
                       "bluetooth", "zigbee", "rtos", "freertos"},
        "算法/数学": {"algorithm", "graph", "dp_", "segment_tree", "fenwick", "hash",
                      "crypto", "numerical", "optimization", "geometry", "parallel"},
    }

    COMPETITION_TYPES = {
        "挑战杯/大创": {
            "keywords": {"创新", "实用", "社会价值", "技术含量", "落地"},
            "weight": 0.35,
        },
        "ACM/蓝桥杯": {
            "keywords": {"算法", "效率", "数据结构", "复杂度", "优化"},
            "weight": 0.20,
        },
        "服创大赛/互联网+": {
            "keywords": {"商业", "用户", "产品", "体验", "市场", "规模化"},
            "weight": 0.25,
        },
        "开源之夏/GSoC": {
            "keywords": {"开源", "社区", "贡献", "协作", "文档", "国际化"},
            "weight": 0.20,
        },
    }

    def analyze(self, meta: ProjectMetadata) -> AgentResult:
        score = 60.0
        strengths: list[str] = []
        weaknesses: list[str] = []
        suggestions: list[str] = []

        # 检测技术栈
        all_code = " ".join(f.path.lower() for f in meta.files)
        all_code += " " + " ".join(d.lower() for d in meta.dependencies)

        detected_techs: dict[str, list[str]] = {}
        for category, keywords in self.COMPETITION_TECH.items():
            matched = [kw for kw in keywords if kw in all_code]
            if matched:
                detected_techs[category] = matched

        # 1. 技术前沿性
        innovation_score = 0
        if "AI/ML" in detected_techs:
            innovation_score += 15
            strengths.append(f"涉及 AI/ML 技术 ({', '.join(detected_techs['AI/ML'][:3])})，这是当前竞赛热点方向")
            if {"llm", "gpt", "transformer", "diffusion"} & set(detected_techs["AI/ML"]):
                innovation_score += 5
                strengths.append("使用了前沿大模型/生成式AI技术，极具创新性")
        if "大数据" in detected_techs:
            innovation_score += 8
            strengths.append("涉及大数据处理技术，适合数据类竞赛")
        if "系统/底层" in detected_techs:
            innovation_score += 8
            strengths.append("涉及系统/底层技术，技术难度高，在竞赛中极具竞争力")
        if "安全" in detected_techs:
            innovation_score += 8
            strengths.append("涉及安全领域技术，专业性强")
        if "IoT/嵌入式" in detected_techs:
            innovation_score += 8
            strengths.append("涉及 IoT/嵌入式技术，软硬结合有亮点")
        if "算法/数学" in detected_techs:
            innovation_score += 8
            strengths.append("涉及算法/数学优化，适合算法类竞赛")

        score += innovation_score

        if not detected_techs:
            score -= 10
            weaknesses.append("未检测到明确的竞赛热点技术栈")
            suggestions.append("建议融入 AI、大数据、区块链等当前竞赛热门方向")

        # 2. 项目规模与深度
        if meta.total_lines > 3000:
            score += 8
            strengths.append(f"项目代码量充足（{meta.total_lines:,}行），体现工作量")
        elif meta.total_lines > 1000:
            score += 4
        else:
            score -= 5
            weaknesses.append("代码量不足，在竞赛中难以体现工作量和技术深度")

        # 3. Git 提交历史
        if meta.git_commits > 50:
            score += 5
            strengths.append(f"Git 提交历史丰富（{meta.git_commits} 次提交），展示持续开发过程")
        elif meta.git_commits > 10:
            score += 2
        else:
            score -= 3
            weaknesses.append("Git 提交历史较少，可能看起来像一次性提交的课程作业")

        # 4. 文档质量
        if meta.has_readme and meta.readme_quality_hint == "详细":
            score += 5
            strengths.append("README 文档详尽，有助于评委快速理解项目")
        elif not meta.has_readme:
            score -= 8
            weaknesses.append("缺少 README，竞赛评委无法快速了解项目")
            suggestions.append("为竞赛准备详细的项目文档，包括背景、创新点、技术方案、效果展示")

        # 5. 测试 & CI
        if meta.has_tests:
            score += 5
            strengths.append("包含测试代码，体现代码质量意识")
        if meta.has_ci:
            score += 3
            strengths.append("配置了 CI/CD，展示工程化能力")

        # 6. 多语言
        code_langs = {k: v for k, v in meta.languages.items()
                      if k not in ("Markdown", "JSON", "YAML", "Unknown")}
        if len(code_langs) >= 3:
            score += 3
            strengths.append("使用多种编程语言，展示全栈能力")

        # 7. 竞赛适用性分析
        best_competition = self._recommend_competition(meta, detected_techs)
        suggestions.append(f"推荐参赛方向：{best_competition}")

        # 生成总结
        if score >= 85:
            summary = "竞赛竞争力极强，技术前沿且工程完善，有望冲击高等级奖项"
        elif score >= 70:
            summary = "竞赛竞争力良好，有明确的参赛方向，建议补充文档和演示"
        elif score >= 55:
            summary = "竞赛竞争力一般，需要加强技术创新性和项目包装"
        else:
            summary = "目前竞赛竞争力较弱，建议重构技术选型或选择更聚焦的竞赛方向"

        return self._make_result(
            score=score,
            summary=summary,
            strengths=strengths,
            weaknesses=weaknesses,
            suggestions=suggestions,
            details={
                "detected_techs": {k: v[:5] for k, v in detected_techs.items()},
                "recommended_competition": best_competition,
                "total_lines": meta.total_lines,
                "git_commits": meta.git_commits,
            },
        )

    def _recommend_competition(self, meta: ProjectMetadata,
                                detected_techs: dict[str, list[str]]) -> str:
        if "AI/ML" in detected_techs:
            return "挑战杯/互联网+（AI赛道）—— AI/ML 技术是当前竞赛最大热点"
        if "大数据" in detected_techs:
            return "大数据竞赛（Kaggle/天池/服创大赛）—— 数据处理能力突出"
        if "安全" in detected_techs:
            return "CTF/信息安全竞赛 —— 安全技术专业性强"
        if "系统/底层" in detected_techs:
            return "操作系统/编译器竞赛（如全国大学生系统能力大赛）"
        if "IoT/嵌入式" in detected_techs:
            return "物联网/嵌入式竞赛（如全国大学生物联网设计竞赛）"
        if "Web/全栈" in detected_techs:
            return "服创大赛/计算机设计大赛 —— 适合展示全栈Web项目"
        if meta.total_lines > 5000:
            return "挑战杯/大创 —— 项目规模大，适合综合类竞赛"
        return "计算机设计大赛 —— 综合性较强，门槛适中"