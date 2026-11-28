"""最速下降法（精确线搜索）的几何内核。

二次目标：
    f(x, y) = 1/2 (λ₁ x² + λ₂ y²)
    ∇f(x, y) = (λ₁ x, λ₂ y)
    A = diag(λ₁, λ₂)

一步最速下降 + 精确线搜索：
    g_k = A x_k
    α_k = (g_k·g_k) / (g_k·A g_k) = (g_k·g_k) / (λ₁² x_k² + λ₂² y_k²)
    x_{k+1} = x_k − α_k g_k

对二次函数，精确线搜索保证
    g_{k+1} · g_k = 0
从而相邻两段路径垂直，形成“锯齿”。
"""
from __future__ import annotations

import math
from typing import Any

默认λ1 = 1.0
默认λ2 = 3.0
默认起点 = (1.8, 1.2)
默认步数 = 2
最小λ2, 最大λ2 = 1.2, 10.0


def 目标值(x: float, y: float, λ1: float, λ2: float) -> float:
    return 0.5 * (λ1 * x * x + λ2 * y * y)


def 目标梯度(x: float, y: float, λ1: float, λ2: float) -> tuple[float, float]:
    return (λ1 * x, λ2 * y)


def 精确步长(x: float, y: float, λ1: float, λ2: float) -> float:
    gx, gy = 目标梯度(x, y, λ1, λ2)
    gg = gx * gx + gy * gy
    # g·A g，其中 A = diag(λ1, λ2) 是 Hessian
    gag = λ1 * gx * gx + λ2 * gy * gy
    return 0.0 if gag <= 1e-18 else gg / gag


def 迭代(λ1: float, λ2: float, 起点: tuple[float, float],
       步数: int) -> list[dict[str, Any]]:
    x, y = 起点
    序列: list[dict[str, Any]] = []
    for k in range(步数 + 1):
        gx, gy = 目标梯度(x, y, λ1, λ2)
        fv = 目标值(x, y, λ1, λ2)
        item: dict[str, Any] = {
            "k": k,
            "x": x,
            "y": y,
            "f": fv,
            "gx": gx,
            "gy": gy,
            "grad_norm": math.hypot(gx, gy),
        }
        if k < 步数:
            α = 精确步长(x, y, λ1, λ2)
            nx, ny = x - α * gx, y - α * gy
            item["alpha"] = α
            item["next_x"] = nx
            item["next_y"] = ny
            item["step_len"] = α * math.hypot(gx, gy)
            # 正交性与上一段夹角（此处只对下一项计算，便于阅读）
            if k > 0:
                prev = 序列[k - 1]
                pgx, pgy = prev["gx"], prev["gy"]
                denom = (math.hypot(gx, gy) * math.hypot(pgx, pgy)) or 1.0
                item["orthogonality_prev"] = abs(gx * pgx + gy * pgy) / denom
                item["angle_prev_deg"] = math.degrees(math.acos(max(-1.0, min(
                    1.0, abs(gx * pgx + gy * pgy) / denom))))
            x, y = nx, ny
        序列.append(item)

    # 补上最后一项与上一项的正交性/夹角
    if len(序列) >= 2:
        last = 序列[-1]
        prev = 序列[-2]
        denom = last["grad_norm"] * prev["grad_norm"] or 1.0
        val = abs(last["gx"] * prev["gx"] + last["gy"] * prev["gy"]) / denom
        last["orthogonality_prev"] = val
        last["angle_prev_deg"] = math.degrees(math.acos(max(-1.0, min(1.0, val))))
    return 序列


def 验证(λ1: float, λ2: float, 起点: tuple[float, float],
       步数: int) -> dict[str, Any]:
    序列 = 迭代(λ1, λ2, 起点, 步数)
    最大正交 = 0.0
    最小下降 = math.inf
    最大递推误差 = 0.0
    最大水平误差 = 0.0
    最大切点误差 = 0.0
    最大线搜索误差 = 0.0
    for k, it in enumerate(序列):
        if k > 0:
            prev = 序列[k - 1]
            gx, gy = it["gx"], it["gy"]
            pgx, pgy = prev["gx"], prev["gy"]
            denom = (math.hypot(gx, gy) * math.hypot(pgx, pgy)) or 1.0
            最大正交 = max(最大正交, abs(gx * pgx + gy * pgy) / denom)
            最小下降 = min(最小下降, prev["f"] - it["f"])
            # 上一步终点应落在新等值线上：g_k · (x_k − x_{k-1}) = 0
            dx, dy = it["x"] - prev["x"], it["y"] - prev["y"]
            最大切点误差 = max(最大切点误差, abs(gx * dx + gy * dy))
        if k < 步数:
            α = it["alpha"]
            x, y = it["x"], it["y"]
            gx, gy = it["gx"], it["gy"]
            nx, ny = it["next_x"], it["next_y"]
            最大递推误差 = max(最大递推误差,
                          abs(nx - (x - α * gx)) + abs(ny - (y - α * gy)))
            最大水平误差 = max(最大水平误差,
                          abs(目标值(nx, ny, λ1, λ2) - 序列[k + 1]["f"]))
            # 数值检查：沿该方向 α_k 是极小点（左右各取一点）
            if α > 1e-14:
                for δ in (0.02 * α, 0.1 * α, 0.3 * α):
                    for s in (-1.0, 1.0):
                        xx = x - (α + s * δ) * gx
                        yy = y - (α + s * δ) * gy
                        fval = 目标值(xx, yy, λ1, λ2)
                        最大线搜索误差 = max(最大线搜索误差,
                                      max(0.0, 序列[k + 1]["f"] - fval))
    return {
        "iterates": len(序列),
        "levels": [it["f"] for it in 序列],
        "max_orthogonality": 最大正交,
        "max_orthogonality_deg_error": math.degrees(math.asin(min(1.0, 最大正交))),
        "min_decrease": 最小下降,
        "max_recurrence_error": 最大递推误差,
        "max_level_error": 最大水平误差,
        "max_tangency_error": 最大切点误差,
        "max_line_search_error": 最大线搜索误差,
        "condition_number": λ1 / λ2 if λ1 >= λ2 else λ2 / λ1,
        "final_norm": math.hypot(序列[-1]["x"], 序列[-1]["y"]),
        "sequence": 序列,
    }


def 等值线参数(λ1: float, λ2: float, C: float) -> tuple[float, float]:
    """f=C 的椭圆半轴。"""
    return (math.sqrt(max(0.0, 2.0 * C / λ1)),
            math.sqrt(max(0.0, 2.0 * C / λ2)))
