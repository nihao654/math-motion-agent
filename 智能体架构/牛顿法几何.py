"""牛顿法 vs 最速下降（二次型）的几何内核。

二次目标（为看清几何，取 b=0、极小点 x*=0）：

    f(x) = 1/2 xᵀQx，Q = diag(λ₁, λ₂) ≻ 0
    g(x) = Qx
    F = Q

牛顿法：

    x^{k+1} = x^k − Q^{-1} g(x^k)
    x^1 = x^0 − Q^{-1}Qx^0 = 0 = x*

一次迭代直达极小点。

最速下降 + 精确线搜索：

    d_SD = −g(x^0) = −Qx^0
    α = (g·g)/(g·Qg)
    x^1_SD = x^0 − αg

对二次函数，相邻两步的梯度正交，路径锯齿；只有初始梯度恰好是 Q 的特征向量时，
最速下降才一步到达 x*（习题 8.18）。牛顿法没有这个限制。
"""
from __future__ import annotations

import math
from typing import Any

默认λ1 = 1.0
默认λ2 = 4.0
默认起点 = (2.6, 1.6)
默认SD步数 = 6
容差 = 1e-8


def 目标值(x: float, y: float, λ1: float, λ2: float) -> float:
    return 0.5 * (λ1 * x * x + λ2 * y * y)


def 目标梯度(x: float, y: float, λ1: float, λ2: float) -> tuple[float, float]:
    return (λ1 * x, λ2 * y)


def 海森矩阵(λ1: float, λ2: float) -> list[list[float]]:
    return [[λ1, 0.0], [0.0, λ2]]


def 牛顿一步(x: float, y: float, λ1: float, λ2: float) -> tuple[float, float]:
    """x^1 = x − Q^{-1}g = 0。"""
    gx, gy = 目标梯度(x, y, λ1, λ2)
    return (x - gx / λ1, y - gy / λ2)


def 精确步长(x: float, y: float, λ1: float, λ2: float) -> float:
    gx, gy = 目标梯度(x, y, λ1, λ2)
    gg = gx * gx + gy * gy
    gag = λ1 * gx * gx + λ2 * gy * gy
    return 0.0 if gag <= 1e-18 else gg / gag


def 最速下降路径(x: float, y: float, λ1: float, λ2: float,
        步数: int) -> list[dict[str, Any]]:
    点 = []
    for k in range(步数 + 1):
        gx, gy = 目标梯度(x, y, λ1, λ2)
        fv = 目标值(x, y, λ1, λ2)
        item = {"k": k, "x": x, "y": y, "f": fv, "gx": gx, "gy": gy,
                "gn": math.hypot(gx, gy)}
        if k > 0:
            prev = 点[k - 1]
            denom = (item["gn"] * prev["gn"]) or 1.0
            item["orth"] = abs(gx * prev["gx"] + gy * prev["gy"]) / denom
        if k < 步数:
            α = 精确步长(x, y, λ1, λ2)
            item["alpha"] = α
            item["step_len"] = α * item["gn"]
            nx, ny = x - α * gx, y - α * gy
            item["next_x"] = nx
            item["next_y"] = ny
            x, y = nx, ny
        点.append(item)
    return 点


def 角度(u: tuple[float, float], v: tuple[float, float]) -> float:
    nu, nv = math.hypot(*u), math.hypot(*v)
    if nu == 0 or nv == 0:
        return 0.0
    c = max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / (nu * nv)))
    return math.degrees(math.acos(c))


def 是否特征方向(x: float, y: float, tol: float = 1e-7) -> bool:
    """起点是否在 Q 的主轴上（即 x 或 y 分量为 0）。"""
    return abs(x) < tol or abs(y) < tol


def 验证(λ1: float, λ2: float, 起点: tuple[float, float],
        sd步数: int = 默认SD步数) -> dict[str, Any]:
    x0, y0 = 起点
    gx, gy = 目标梯度(x0, y0, λ1, λ2)
    nx, ny = 牛顿一步(x0, y0, λ1, λ2)
    newton_error = math.hypot(nx, ny)
    newton_residual = math.hypot(λ1 * nx, λ2 * ny)
    sd = 最速下降路径(x0, y0, λ1, λ2, sd步数)
    最大正交 = 0.0
    最小下降 = math.inf
    for k in range(1, len(sd)):
        a, b = sd[k - 1], sd[k]
        最大正交 = max(最大正交, b.get("orth", 0.0))
        最小下降 = min(最小下降, a["f"] - b["f"])
    方向N = (nx - x0, ny - y0)
    方向SD = (-gx, -gy)
    角度差 = 角度(方向N, 方向SD)
    return {
        "newton": {"x": nx, "y": ny, "error": newton_error,
                   "residual": newton_residual,
                   "direction": list(方向N), "angle_to_sd": 角度差},
        "sd": {"points": sd, "steps": sd步数,
               "final_error": math.hypot(sd[-1]["x"], sd[-1]["y"]),
               "direction": list(方向SD),
               "max_orthogonality": 最大正交,
               "min_decrease": 最小下降},
        "gradient": [gx, gy],
        "eigen_start": 是否特征方向(x0, y0),
        "condition_number": λ2 / λ1 if λ2 >= λ1 else λ1 / λ2,
        "level0": 目标值(x0, y0, λ1, λ2),
    }
