"""最优化一阶必要条件（FONC）边界点演示的几何内核。

统一约定
--------
可行域：Ω = {(x, y) : x²/a² + y²/b² ≤ 1}（椭圆，凸集）。
目标：  f(x, y) = -x + αy + (β/2)y²
梯度：  ∇f(x, y) = (-1, α + βy)

在光滑边界点 x(θ) = (a cosθ, b sinθ)：
- 外法向 n = (x/a², y/b²) / ‖·‖；
- 切向 t = (a sinθ, -b cosθ) / ‖·‖；
- 可行方向锥（切锥）= {d : n·d ≤ 0}，即朝内的半平面；
- 可行方向参数化 d(ψ) = n_in cosψ + t sinψ，ψ ∈ [-90°, 90°]，
  ψ = ±90° 为切向极限，|ψ| < 90° 为严格可行方向。

FONC：若 x 是局部极小点，则 ∀d∈T，⟨∇f(x), d⟩ ≥ 0。
对光滑凸边界，这等价于 ∇f(x) 沿内法向：
    ∇f = -λ n（λ ≥ 0），即切向分量 g_t = 0 且 g·n < 0。
"""
from __future__ import annotations

import math
from typing import Any

π = math.pi


def 单位向量(v: tuple[float, float] | list[float]) -> tuple[float, float]:
    n = math.hypot(v[0], v[1])
    if n == 0:
        raise ValueError("零向量没有单位方向。")
    return (v[0] / n, v[1] / n)


def 椭圆点(a: float, b: float, θ: float) -> tuple[float, float]:
    return (a * math.cos(θ), b * math.sin(θ))


def 外法向(a: float, b: float, 点: tuple[float, float]) -> tuple[float, float]:
    x, y = 点
    return 单位向量((x / (a * a), y / (b * b)))


def 切向(a: float, b: float, θ: float) -> tuple[float, float]:
    """与 θ 参数曲线相切、且与 (a sinθ, -b cosθ) 同向的单位切向。"""
    return 单位向量((a * math.sin(θ), -b * math.cos(θ)))


def 目标值(α: float, β: float, 点: tuple[float, float]) -> float:
    x, y = 点
    return -x + α * y + 0.5 * β * y * y


def 目标梯度(α: float, β: float, 点: tuple[float, float]) -> tuple[float, float]:
    _, y = 点
    return (-1.0, α + β * y)


def 可行方向(a: float, b: float, θ: float, ψ: float) -> tuple[float, float]:
    """d(ψ) = n_in cosψ + t sinψ，ψ 用弧度。"""
    点 = 椭圆点(a, b, θ)
    n_in = (-外法向(a, b, 点)[0], -外法向(a, b, 点)[1])
    t = 切向(a, b, θ)
    return (
        n_in[0] * math.cos(ψ) + t[0] * math.sin(ψ),
        n_in[1] * math.cos(ψ) + t[1] * math.sin(ψ),
    )


def 内积(u: tuple[float, float], v: tuple[float, float]) -> float:
    return u[0] * v[0] + u[1] * v[1]


def 夹角_度(u: tuple[float, float], v: tuple[float, float]) -> float:
    nu, nv = math.hypot(*u), math.hypot(*v)
    if nu == 0 or nv == 0:
        return 0.0
    c = max(-1.0, min(1.0, 内积(u, v) / (nu * nv)))
    return math.degrees(math.acos(c))


def 点到椭圆边界误差(a: float, b: float, 点: tuple[float, float]) -> float:
    x, y = 点
    return abs(x * x / (a * a) + y * y / (b * b) - 1.0)


def 切向条件(a: float, b: float, α: float, β: float,
         点: tuple[float, float]) -> float:
    """∇f 与椭圆梯度 (2x/a², 2y/b²) 的叉积；为 0 表示等高线与边界相切。"""
    x, y = 点
    gx, gy = 目标梯度(α, β, 点)
    ex, ey = 2 * x / (a * a), 2 * y / (b * b)
    return gx * ey - gy * ex


def 计算_α_使相切(a: float, b: float, θ: float, β: float) -> float:
    """给定 x₂ 的角度 θ，选取 α 使 ∇f 在该点沿内法向。

    要求 g_y = α + βy = -a² y / (x b²)，即等高线在 x₂ 与椭圆相切。
    """
    点 = 椭圆点(a, b, θ)
    x, y = 点
    if abs(x) < 1e-9:
        raise ValueError("θ 不能取 ±90°（x=0 时无法用该公式定 α）。")
    g_y = -a * a * y / (x * b * b)
    return g_y - β * y


def 点分析(a: float, b: float, α: float, β: float, θ: float,
        ψ: float, tol: float = 1e-7) -> dict[str, Any]:
    """在边界点 x(θ) 处计算梯度、法向、切锥、扫描极值和 FONC 判定。"""
    点 = 椭圆点(a, b, θ)
    g = 目标梯度(α, β, 点)
    n_out = 外法向(a, b, 点)
    n_in = (-n_out[0], -n_out[1])
    t = 切向(a, b, θ)
    g_out = 内积(g, n_out)
    g_in = 内积(g, n_in)
    g_t = 内积(g, t)
    d = 可行方向(a, b, θ, ψ)
    d_dot = 内积(g, d)
    d_angle = 夹角_度(g, d)
    可行 = 内积(n_out, d) < 0

    # 在闭切锥上扫描，得到最小内积（切向端点也计入）
    最小内积 = math.inf
    最小ψ = 0.0
    样本数 = 4001
    for k in range(样本数):
        ψk = -π / 2 + π * k / (样本数 - 1)
        dk = 可行方向(a, b, θ, ψk)
        v = 内积(g, dk)
        if v < 最小内积:
            最小内积, 最小ψ = v, ψk

    # 光滑凸边界上：FONC ⇔ 切向分量为 0 且梯度指向内侧
    fonc = abs(g_t) <= tol and g_out < 0

    return {
        "theta_deg": math.degrees(θ),
        "position": [点[0], 点[1]],
        "gradient": [g[0], g[1]],
        "normal_out": [n_out[0], n_out[1]],
        "normal_in": [n_in[0], n_in[1]],
        "tangent": [t[0], t[1]],
        "g_dot_out": g_out,
        "g_dot_in": g_in,
        "g_tangent": g_t,
        "psi_deg": math.degrees(ψ),
        "d": [d[0], d[1]],
        "d_feasible": 可行,
        "dot_d": d_dot,
        "angle_deg": d_angle,
        "min_dot": 最小内积,
        "min_psi_deg": math.degrees(最小ψ),
        "fonc": fonc,
        "boundary_error": 点到椭圆边界误差(a, b, 点),
        "tangency_cross": 切向条件(a, b, α, β, 点),
        "f_value": 目标值(α, β, 点),
    }


def 数值梯度(α: float, β: float, 点: tuple[float, float],
         h: float = 1e-6) -> tuple[float, float]:
    """中心差分，供独立核验使用。"""
    x, y = 点
    fx1 = 目标值(α, β, (x + h, y))
    fx0 = 目标值(α, β, (x - h, y))
    fy1 = 目标值(α, β, (x, y + h))
    fy0 = 目标值(α, β, (x, y - h))
    return ((fx1 - fx0) / (2 * h), (fy1 - fy0) / (2 * h))
