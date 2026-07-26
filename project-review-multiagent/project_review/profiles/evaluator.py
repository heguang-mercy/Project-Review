"""场景感知评估引擎 —— 根据场景配置对项目进行定制化评分."""

from typing import Any

from project_review.core.analyzer import ProjectMetadata
from project_review.core.agent import AgentResult, score_to_grade
from project_review.profiles import ProfileDef, get_profile, BUILTIN_PROFILES


def evaluate_with_profile(
    meta: ProjectMetadata,
    agent_results: list[AgentResult],
    profile_id: str,
) -> dict[str, Any]:
    """根据场景配置重新评估项目，返回场景化评分."""
    profile = get_profile(profile_id)
    if profile is None:
        return {"error": f"Unknown profile: {profile_id}"}

    # 收集所有文本用于关键词检测
    all_text = " ".join(f.path.lower() for f in meta.files)
    all_text += " " + " ".join(d.lower() for d in meta.dependencies)
    all_text += " " + meta.name.lower()

    # 按场景维度计算分数
    dimension_scores = _compute_dimension_scores(meta, agent_results, profile, all_text)

    # 加权总分
    weighted_score = profile.apply_weights(dimension_scores)

    # 加分项
    bonuses = _apply_bonus_rules(meta, profile)
    bonus_total = sum(b["bonus"] for b in bonuses)

    # 扣分项
    penalties = _apply_penalty_rules(meta, profile)
    penalty_total = sum(p["penalty"] for p in penalties)

    # 最终分数
    final_score = min(max(weighted_score + bonus_total + penalty_total, 0), 100)
    final_grade = profile.to_grade(final_score)

    # 关键词匹配分析
    keyword_matches = _match_keywords(all_text, profile)

    return {
        "profile_id": profile_id,
        "profile_name": profile.name,
        "profile_description": profile.description,
        "profile_category": profile.category,
        "dimension_scores": dimension_scores,
        "dimension_details": [
            {
                "name": dim.name,
                "key": dim.key,
                "weight": dim.weight,
                "score": dimension_scores.get(dim.key, 0),
                "weighted": round(dimension_scores.get(dim.key, 0) * dim.weight, 1),
            }
            for dim in profile.dimensions
        ],
        "weighted_score": weighted_score,
        "bonuses": bonuses,
        "bonus_total": bonus_total,
        "penalties": penalties,
        "penalty_total": penalty_total,
        "final_score": round(final_score, 1),
        "final_grade": final_grade,
        "keyword_matches": keyword_matches,
        "agent_results": [r.to_dict() for r in agent_results],
    }


def _compute_dimension_scores(
    meta: ProjectMetadata,
    agent_results: list[AgentResult],
    profile: ProfileDef,
    all_text: str,
) -> dict[str, float]:
    """根据场景维度计算各维度分数."""
    scores: dict[str, float] = {}

    # 从 agent_results 中提取基础分数
    agent_scores = {r.agent_name: r.overall_score for r in agent_results}

    # 通用维度映射：将 agent 分数映射到场景维度
    dimension_mapping = {
        "innovation": ["competition"],
        "tech_innovation": ["competition"],
        "academic_innovation": ["competition"],
        "engineering": ["code_quality"],
        "engineering_quality": ["code_quality"],
        "code_quality": ["code_quality"],
        "documentation": ["code_quality", "github_brand"],
        "practical_value": ["graduation"],
        "social_value": ["graduation"],
        "social_impact": ["graduation"],
        "business_value": ["competition"],
        "presentation": ["graduation"],
        "workload": ["graduation"],
        "implementation": ["code_quality"],
        "system_implementation": ["code_quality"],
        "research_depth": ["graduation"],
        "algorithm_efficiency": ["competition"],
        "problem_modeling": ["competition"],
        "standardization": ["code_quality"],
        "requirement_understanding": ["graduation"],
        "solution_completeness": ["code_quality"],
        "deployability": ["graduation"],
        "vulnerability_discovery": ["competition"],
        "attack_technique": ["competition"],
        "defense_solution": ["competition"],
        "attack_defense": ["competition"],
        "report_quality": ["code_quality"],
        "algorithm_theory": ["graduation"],
        "experiment_analysis": ["graduation"],
        "experiment_validation": ["graduation"],
        "experiment": ["graduation"],
        "literature_review": ["graduation"],
        "thesis_format": ["code_quality"],
        "requirement_analysis": ["graduation"],
        "system_design": ["code_quality"],
        "testing_quality": ["code_quality"],
        "project_management": ["code_quality"],
        "model_innovation": ["competition", "graduation"],
        "data_processing": ["graduation"],
        "data_analysis": ["graduation"],
        "data_engineering": ["graduation"],
        "visualization": ["graduation"],
        "model_application": ["graduation"],
        "business_insight": ["graduation"],
        "security_analysis": ["competition"],
        "tool_development": ["code_quality"],
        "api_design": ["code_quality"],
        "performance": ["code_quality"],
        "community": ["github_brand", "star_potential"],
        "ecosystem": ["github_brand"],
        "pain_point": ["star_potential"],
        "usability": ["github_brand"],
        "efficiency": ["star_potential"],
        "cross_platform": ["code_quality"],
        "model_quality": ["competition", "graduation"],
        "demo_experience": ["graduation"],
        "novelty": ["competition"],
        "customizability": ["code_quality"],
        "content_quality": ["github_brand"],
        "organization": ["code_quality"],
        "coverage": ["star_potential"],
        "update_frequency": ["github_brand"],
        "community_contrib": ["github_brand"],
        "reproducibility": ["code_quality"],
        "paper_correspondence": ["graduation"],
        "benchmark": ["graduation"],
        "team_capability": ["graduation"],
        "product_maturity": ["code_quality"],
    }

    for dim in profile.dimensions:
        mapped_agents = dimension_mapping.get(dim.key, ["code_quality"])
        relevant_scores = [agent_scores[a] for a in mapped_agents if a in agent_scores]
        if relevant_scores:
            base_score = sum(relevant_scores) / len(relevant_scores)
        else:
            base_score = 50.0

        # 根据关键词微调
        adjustment = 0.0
        if profile.tech_keywords:
            high_weight_kws = profile.tech_keywords.get("高权重", [])
            bonus_kws = profile.tech_keywords.get("加分", [])
            all_kws = high_weight_kws + bonus_kws
            kw_matches = sum(1 for kw in all_kws if kw.lower() in all_text.lower())
            adjustment = min(kw_matches * 3, 15)

        scores[dim.key] = round(min(max(base_score + adjustment, 0), 100), 1)

    return scores


def _apply_bonus_rules(meta: ProjectMetadata, profile: ProfileDef) -> list[dict[str, Any]]:
    """应用加分规则."""
    bonuses = []
    for rule in profile.bonus_rules:
        condition = rule["condition"]
        if condition == "has_web_ui":
            # 检查是否有 Web 相关文件
            web_indicators = ["streamlit", "gradio", "flask", "django", "fastapi",
                              "react", "vue", "html", "app.py", "web.py"]
            all_text = " ".join(f.path.lower() for f in meta.files)
            if any(ind in all_text for ind in web_indicators):
                bonuses.append(rule)
        elif condition == "has_demo_video":
            # 检查是否有视频文件
            video_exts = [".mp4", ".gif", ".webm", ".mov"]
            has_video = any(f.path.endswith(tuple(video_exts)) for f in meta.files)
            if has_video:
                bonuses.append(rule)
    return bonuses


def _apply_penalty_rules(meta: ProjectMetadata, profile: ProfileDef) -> list[dict[str, Any]]:
    """应用扣分规则."""
    penalties = []
    for rule in profile.penalty_rules:
        condition = rule["condition"]
        if condition == "no_readme" and not meta.has_readme:
            penalties.append(rule)
    return penalties


def _match_keywords(all_text: str, profile: ProfileDef) -> dict[str, list[str]]:
    """匹配场景关键词."""
    matches: dict[str, list[str]] = {}
    for category, keywords in profile.tech_keywords.items():
        matched = [kw for kw in keywords if kw.lower() in all_text.lower()]
        if matched:
            matches[category] = matched
    return matches


def evaluate_multi_profile(
    meta: ProjectMetadata,
    agent_results: list[AgentResult],
    profile_ids: list[str],
) -> list[dict[str, Any]]:
    """使用多个场景评估同一项目，返回对比结果."""
    results = []
    for pid in profile_ids:
        result = evaluate_with_profile(meta, agent_results, pid)
        if "error" not in result:
            results.append(result)
    return results


def auto_evaluate(
    meta: ProjectMetadata,
    agent_results: list[AgentResult],
) -> dict[str, Any]:
    """自动检测项目类型并用最佳场景评估."""
    from project_review.profiles.classifier import classify_project

    classification = classify_project(meta)

    # 用推荐的场景分别评估
    comp_results = evaluate_multi_profile(
        meta, agent_results,
        classification.recommended_competition_profiles[:2],
    )
    grad_results = evaluate_multi_profile(
        meta, agent_results,
        classification.recommended_graduation_profiles[:2],
    )
    github_results = evaluate_multi_profile(
        meta, agent_results,
        classification.recommended_github_profiles[:1],
    )

    return {
        "classification": {
            "primary_type": classification.primary_type,
            "primary_label": classification.primary_label,
            "confidence": classification.confidence,
            "all_type_scores": classification.all_scores,
        },
        "competition_evaluations": comp_results,
        "graduation_evaluations": grad_results,
        "github_evaluations": github_results,
        "agent_results": [r.to_dict() for r in agent_results],
    }