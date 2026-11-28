"""水平集演示的几何内核：双谷曲面、截平面与等高线参数化。

曲面（双高斯谷 + 鞍点 + 远处平台）：

    f(x, y) = 1 − exp(−((x−1)² + y²)/a) − exp(−((x+1)² + y²)/a),  a = 0.8

- 两个谷底：(±1, 0)，f ≈ −0.0067；
- 鞍点：(0, 0)，f ≈ 0.427；
- 远处 f → 1，曲面有界，适合在有限窗口里同时看到两个谷、鞍点和截平面。

水平集：S_C = {(x, y) : f(x, y) = C}。
当 C 低于鞍点值时，S_C 由两条互不相连的闭合等高线组成（老师说的“截出来两条曲线”）；
C 等于鞍点值时两支在鞍点相接；C 高于鞍点值时合并为一条闭合曲线。

本模块只做几何计算，不参与渲染。
"""
from __future__ import annotations

import bisect
import math
from typing import Any

A_GAUSS = 0.8
默认域 = 2.5
默认C = 0.30
参考C = [0.15, 0.30, 0.4269904062796198, 0.60, 0.80]
井 = [(-1.0, 0.0), (1.0, 0.0)]
鞍点值 = 1.0 - 2.0 * math.exp(-1.0 / A_GAUSS)


def 目标值(x: float, y: float) -> float:
    u1 = (x - 1.0) ** 2 + y * y
    u2 = (x + 1.0) ** 2 + y * y
    return 1.0 - math.exp(-u1 / A_GAUSS) - math.exp(-u2 / A_GAUSS)


def 目标梯度(x: float, y: float) -> tuple[float, float]:
    u1 = (x - 1.0) ** 2 + y * y
    u2 = (x + 1.0) ** 2 + y * y
    e1 = math.exp(-u1 / A_GAUSS)
    e2 = math.exp(-u2 / A_GAUSS)
    gx = (2.0 * (x - 1.0) / A_GAUSS) * e1 + (2.0 * (x + 1.0) / A_GAUSS) * e2
    gy = (2.0 * y / A_GAUSS) * (e1 + e2)
    return (gx, gy)


def 数值梯度(x: float, y: float, h: float = 1e-6) -> tuple[float, float]:
    return (
        (目标值(x + h, y) - 目标值(x - h, y)) / (2 * h),
        (目标值(x, y + h) - 目标值(x, y - h)) / (2 * h),
    )


def _半径函数(C: float, θ: float, 井符号: int | None):
    cosθ, sinθ = math.cos(θ), math.sin(θ)

    if 井符号 is None:
        def g(r: float) -> float:
            return 目标值(r * cosθ, r * sinθ) - C
    else:
        def g(r: float) -> float:
            x = 井符号 + r * cosθ
            return 目标值(x, r * sinθ) - C
    return g


def 首个半径(C: float, θ: float, 井符号: int | None,
         rmax: float = 4.5, 样本: int = 900) -> float:
    """沿射线找第一个 f=C 的交点（从 f<C 穿到 f>C）。"""
    g = _半径函数(C, θ, 井符号)
    r_prev = 0.0
    v_prev = g(0.0)
    for i in range(1, 样本 + 1):
        r = rmax * i / 样本
        v = g(r)
        if v_prev <= 0.0 <= v:
            lo, hi = r_prev, r
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                if g(mid) <= 0.0:
                    lo = mid
                else:
                    hi = mid
            return 0.5 * (lo + hi)
        r_prev, v_prev = r, v
    raise ValueError(f"C={C} 在 θ={θ} 方向没有找到水平集交点。")


def 轮廓(C: float, 点数: int = 720) -> list[dict[str, Any]]:
    """返回 S_C 的分支列表；C<鞍点 两支，C=鞍点 两支相接，C>鞍点 一支。"""
    if C <= 鞍点值 + 1e-8:
        分支 = []
        for s in (-1, 1):
            pts = []
            for k in range(点数):
                θ = 2.0 * math.pi * k / 点数
                r = 首个半径(C, θ, s)
                pts.append((s + r * math.cos(θ), r * math.sin(θ)))
            分支.append({"well": s, "points": pts})
        分支.sort(key=lambda b: sum(p[0] for p in b["points"]) / 点数)
    else:
        pts = []
        for k in range(点数):
            θ = 2.0 * math.pi * k / 点数
            r = 首个半径(C, θ, None)
            pts.append((r * math.cos(θ), r * math.sin(θ)))
        分支 = [{"well": None, "points": pts}]

    for i, b in enumerate(分支):
        b["name"] = f"分支 {i + 1}"
        b["closed"] = True
    return 分支


def 弧长表(点列: list[tuple[float, float]]) -> tuple[list[float], float]:
    累计 = [0.0]
    for i in range(1, len(点列)):
        x0, y0 = 点列[i - 1]
        x1, y1 = 点列[i]
        累计.append(累计[-1] + math.hypot(x1 - x0, y1 - y0))
    x0, y0 = 点列[-1]
    x1, y1 = 点列[0]
    总长 = 累计[-1] + math.hypot(x1 - x0, y1 - y0)
    return 累计, 总长


def 弧长取点(点列: list[tuple[float, float]], t: float) -> tuple[float, float]:
    """按归一化弧长 t∈[0,1] 取点（闭合曲线）。"""
    t = t % 1.0
    累计, 总长 = 弧长表(点列)
    target = t * 总长
    i = bisect.bisect_right(累计, target) - 1
    i = max(0, min(i, len(点列) - 1))
    j = (i + 1) % len(点列)
    seg = 累计[j] - 累计[i] if j != 0 else 总长 - 累计[i]
    frac = 0.0 if seg <= 1e-15 else (target - 累计[i]) / seg
    x0, y0 = 点列[i]
    x1, y1 = 点列[j]
    return (x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac)


def 解析切向(x: float, y: float) -> tuple[float, float]:
    """水平集的单位切向：把 ∇f 旋转 90°，即 (f_y, −f_x) / ‖·‖。"""
    gx, gy = 目标梯度(x, y)
    n = math.hypot(gx, gy) or 1.0
    return (gy / n, -gx / n)


def 折线切向(点列: list[tuple[float, float]], t: float,
        δ: float = 1e-4) -> tuple[float, float]:
    a = 弧长取点(点列, t - δ)
    b = 弧长取点(点列, t + δ)
    tx, ty = b[0] - a[0], b[1] - a[1]
    n = math.hypot(tx, ty) or 1.0
    return (tx / n, ty / n)


def 精修点(p: tuple[float, float], C: float) -> tuple[float, float]:
    """沿 ∇f 用几步 Newton 把折线插值点拉回 f=C 的水平集上。"""
    x, y = p
    for _ in range(4):
        gx, gy = 目标梯度(x, y)
        fv = 目标值(x, y) - C
        d = gx * gx + gy * gy
        if d < 1e-18:
            break
        x -= fv * gx / d
        y -= fv * gy / d
    return (x, y)


def 取点与切向(点列: list[tuple[float, float]], t: float,
          C: float | None = None) -> tuple[tuple[float, float], tuple[float, float]]:
    """按归一化弧长取点；切向取解析切向，并用折线方向定朝向。"""
    p = 弧长取点(点列, t)
    if C is not None:
        p = 精修点(p, C)
    tvec = 解析切向(*p)
    chord = 折线切向(点列, t)
    if tvec[0] * chord[0] + tvec[1] * chord[1] < 0:
        tvec = (-tvec[0], -tvec[1])
    return p, tvec


def 验证(C: float) -> dict[str, Any]:
    分支 = 轮廓(C)
    最大水平误差 = 0.0
    最大正交误差 = 0.0
    最大折线偏差 = 0.0
    最小x = math.inf
    最大x = -math.inf
    最小y = math.inf
    最大y = -math.inf
    for b in 分支:
        点列 = b["points"]
        for x, y in 点列:
            最大水平误差 = max(最大水平误差, abs(目标值(x, y) - C))
            最小x, 最大x = min(最小x, x), max(最大x, x)
            最小y, 最大y = min(最小y, y), max(最大y, y)
        for k in range(128):
            t = k / 128
            p, tvec = 取点与切向(点列, t, C)
            g = 目标梯度(*p)
            最大正交误差 = max(最大正交误差, abs(g[0] * tvec[0] + g[1] * tvec[1]))
            chord = 折线切向(点列, t)
            cosang = max(-1.0, min(1.0, tvec[0] * chord[0] + tvec[1] * chord[1]))
            最大折线偏差 = max(最大折线偏差, math.degrees(math.acos(cosang)))
    return {
        "level": C,
        "components": len(分支),
        "max_level_error": 最大水平误差,
        "max_orthogonality_error": 最大正交误差,
        "max_polyline_deviation_deg": 最大折线偏差,
        "x_range": [最小x, 最大x],
        "y_range": [最小y, 最大y],
        "saddle_value": 目标值(0.0, 0.0),
        "well_values": [目标值(*w) for w in 井],
    }


def 曲线面积(点列: list[tuple[float, float]]) -> float:
    """鞋带公式，仅用于展示。"""
    s = 0.0
    for i in range(len(点列)):
        x0, y0 = 点列[i]
        x1, y1 = 点列[(i + 1) % len(点列)]
        s += x0 * y1 - x1 * y0
    return abs(s) * 0.5


def 连通分支数(C: float, 域: float = 默认域, N: int = 160) -> int:
    """用网格洪泛独立数一数 {f < C} 的连通分支，验证“一个 C 对应几条曲线”。"""
    网格 = [[False] * N for _ in range(N)]
    for i in range(N):
        x = -域 + 2 * 域 * (i + 0.5) / N
        for j in range(N):
            y = -域 + 2 * 域 * (j + 0.5) / N
            网格[i][j] = 目标值(x, y) < C

    已访问 = [[False] * N for _ in range(N)]
    分支 = 0
    最小格数 = max(3, N * N // 5000)
    for i in range(N):
        for j in range(N):
            if not 网格[i][j] or 已访问[i][j]:
                continue
            栈 = [(i, j)]
            已访问[i][j] = True
            大小 = 0
            while 栈:
                a, b = 栈.pop()
                大小 += 1
                for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    na, nb = a + da, b + db
                    if 0 <= na < N and 0 <= nb < N and 网格[na][nb] and not 已访问[na][nb]:
                        已访问[na][nb] = True
                        栈.append((na, nb))
            if 大小 >= 最小格数:
                分支 += 1
    return 分支
