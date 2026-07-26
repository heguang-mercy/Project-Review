"""评分计算工具 —— 归一化、加权融合、置信度评估."""

import math
from typing import Sequence


def normalize_score(raw: float, min_val: float = 0.0, max_val: float = 100.0) -> float:
    """将原始分数归一化到 [0, 100] 区间."""
    clamped = max(min_val, min(max_val, raw))
    return round(clamped, 1)


def weighted_average(scores: Sequence[float], weights: Sequence[float] | None = None) -> float:
    """计算加权平均分，支持自定义权重."""
    if not scores:
        return 0.0
    if weights is None:
        weights = [1.0] * len(scores)
    if len(scores) != len(weights):
        raise ValueError("scores and weights must have the same length")
    total_weight = sum(weights)
    if total_weight == 0:
        return 0.0
    return sum(s * w for s, w in zip(scores, weights)) / total_weight


def confidence_interval(scores: Sequence[float], z: float = 1.96) -> tuple[float, float, float]:
    """计算评分的置信区间 (95% 默认).

    Returns:
        (mean, lower_bound, upper_bound)
    """
    n = len(scores)
    if n < 2:
        mean = scores[0] if scores else 0.0
        return mean, mean, mean
    mean = sum(scores) / n
    variance = sum((s - mean) ** 2 for s in scores) / (n - 1)
    std_err = math.sqrt(variance / n)
    margin = z * std_err
    return round(mean, 1), round(mean - margin, 1), round(mean + margin, 1)


def compute_improvement_potential(current_score: float, max_score: float = 100.0) -> dict[str, float]:
    """计算改进潜力，使用类似梯度下降的优化思路.

    基于当前分数与满分差距，估算各维度的改进空间。
    参考多目标优化中的 Pareto 前沿分析。
    """
    gap = max_score - current_score
    if gap <= 0:
        return {"potential": 0.0, "urgency": 0.0, "feasibility": 1.0}
    # 使用 sigmoid 函数估算改进可行性
    feasibility = 1.0 / (1.0 + math.exp(-0.1 * (current_score - 50)))
    urgency = gap / max_score
    potential = gap * feasibility
    return {
        "potential": round(potential, 1),
        "urgency": round(urgency, 2),
        "feasibility": round(feasibility, 2),
    }


def ensemble_score(
    agent_scores: dict[str, float],
    method: str = "weighted",
    agent_weights: dict[str, float] | None = None,
) -> float:
    """多智能体评分融合，支持多种集成方法.

    Args:
        agent_scores: {agent_name: score}
        method: "mean" | "weighted" | "median" | "trimmed_mean"
        agent_weights: 自定义权重 (仅 weighted 方法)
    """
    if not agent_scores:
        return 0.0

    values = list(agent_scores.values())

    if method == "mean":
        return round(sum(values) / len(values), 1)
    elif method == "median":
        sorted_vals = sorted(values)
        n = len(sorted_vals)
        if n % 2 == 1:
            return round(sorted_vals[n // 2], 1)
        return round((sorted_vals[n // 2 - 1] + sorted_vals[n // 2]) / 2, 1)
    elif method == "trimmed_mean":
        if len(values) <= 2:
            return round(sum(values) / len(values), 1)
        sorted_vals = sorted(values)
        trimmed = sorted_vals[1:-1]
        return round(sum(trimmed) / len(trimmed), 1)
    elif method == "weighted":
        if agent_weights is None:
            agent_weights = {name: 1.0 for name in agent_scores}
        scores_list = []
        weights_list = []
        for name, score in agent_scores.items():
            scores_list.append(score)
            weights_list.append(agent_weights.get(name, 1.0))
        return weighted_average(scores_list, weights_list)
    else:
        raise ValueError(f"Unknown ensemble method: {method}")


def compute_ranking(
    projects: list[dict[str, float]],
    weights: list[float] | None = None,
) -> list[dict[str, float]]:
    """对多个项目进行综合排名，支持自定义维度权重.

    Args:
        projects: [{"name": str, "score_dim1": float, ...}, ...]
        weights: 各维度权重
    """
    if not projects:
        return []
    dims = [k for k in projects[0] if k != "name"]
    if weights is None:
        weights = [1.0] * len(dims)
    for proj in projects:
        proj["_composite"] = weighted_average(
            [proj[d] for d in dims], weights
        )
    ranked = sorted(projects, key=lambda p: p["_composite"], reverse=True)
    for i, proj in enumerate(ranked):
        proj["_rank"] = i + 1
    return ranked