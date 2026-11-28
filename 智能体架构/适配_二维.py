"""二维场景 → 视图模型的适配层。

每个适配函数只做“取数 + 摆点 + 选颜色”，不做绘制；
绘制逻辑全部在 渲染_通用二维.py。
"""
from __future__ import annotations

import math
from functools import lru_cache
from typing import Any

from 视图模型 import 空视图模型


# ---------------------------------------------------------------------------
# 小工具
# ---------------------------------------------------------------------------
def _椭圆(cx: float, cy: float, rx: float, ry: float, n: int = 160) -> list[list[float]]:
    return [[cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)] for i in range(n)]


def _箭头(x: float, y: float, dx: float, dy: float, 色: str, 宽: float = 1.8) -> dict:
    return {"类型": "箭头", "起点": [x, y], "终点": [x + dx, y + dy], "样式": {"色": 色, "宽": 宽}}


def _点(x: float, y: float, 标签: str = "", 色: str = "accent", r: float = 5) -> dict:
    return {"x": x, "y": y, "标签": 标签, "色": 色, "半径": r}


def _文字(x: float, y: float, 内容: str, 色: str = "ink", 大小: float = 12, 对齐: str = "left") -> dict:
    return {"类型": "文字标注", "位置": [x, y], "内容": 内容, "样式": {"色": 色, "大小": 大小, "对齐": 对齐}}


def _散点(*点: dict) -> dict:
    return {"类型": "散点", "点": list(点)}


def _出现(i: int, n: int) -> dict:
    return {"起": i / max(1, n - 1), "止": 1.0}


def _检查行(scene: dict) -> list[dict]:
    return [{"标签": c.get("name", ""), "值": str(c.get("value", c.get("status", "")))} for c in scene.get("checks", [])]


def _说明(scene: dict, 字段: str = "steps") -> list[dict]:
    return [{"标题": s.get("title", ""), "内容": s.get("body", "")} for s in scene.get(字段, [])]


def _沿线点(pts: list[list[float]], t: float) -> list[float]:
    """按弧长比例 t∈[0,1] 取折线上的点。"""
    if len(pts) < 2:
        return list(pts[0]) if pts else [0.0, 0.0]
    段长 = [math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]) for i in range(1, len(pts))]
    总 = sum(段长)
    if 总 <= 1e-12:
        return list(pts[0])
    目标 = max(0.0, min(1.0, t)) * 总
    已走 = 0.0
    for i, L in enumerate(段长):
        if 已走 + L >= 目标:
            f = (目标 - 已走) / (L or 1.0)
            return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f,
                    pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f]
        已走 += L
    return list(pts[-1])


def _范围(points: list[list[float]], 兜底: float = 3.0, 边距: float = 0.45) -> tuple[list[float], list[float]]:
    xs = [p[0] for p in points] or [-兜底, 兜底]
    ys = [p[1] for p in points] or [-兜底, 兜底]
    m = max(兜底, max(abs(min(xs)), abs(max(xs)), abs(min(ys)), abs(max(ys))) + 边距)
    return [-m, m], [-m, m]


def _统一范围(xr: list[float], yr: list[float], 等比例: bool = True) -> dict:
    return {"x": xr, "y": yr, "等比例": 等比例, "网格": {"主": True, "次": False}}


# ---------------------------------------------------------------------------
# 水平集
# ---------------------------------------------------------------------------
def _双井(x: float, y: float, a: float) -> float:
    u1 = (x - 1) ** 2 + y * y
    u2 = (x + 1) ** 2 + y * y
    return 1 - math.exp(-u1 / a) - math.exp(-u2 / a)


@lru_cache(maxsize=32)
def _水平集曲线(C: float, a: float, 鞍点: float, n: int = 260, rmax: float = 4.2) -> list[list[list[float]]]:
    def 求半径(theta: float, 井: float | None) -> float:
        ct, st = math.cos(theta), math.sin(theta)
        def 差(r: float) -> float:
            x = r * ct if 井 is None else 井 + r * ct
            return _双井(x, r * st, a) - C
        rp, vp = 0.0, 差(0.0)
        M = 520
        for i in range(1, M + 1):
            r = rmax * i / M
            v = 差(r)
            if vp <= 0 <= v:
                lo, hi = rp, r
                for _ in range(46):
                    mid = (lo + hi) / 2
                    if 差(mid) <= 0:
                        lo = mid
                    else:
                        hi = mid
                return (lo + hi) / 2
            rp, vp = r, v
        return math.nan

    分支: list[list[list[float]]] = []
    if C <= 鞍点 + 1e-8:
        for 井 in (-1.0, 1.0):
            pts = []
            for k in range(n):
                th = 2 * math.pi * k / n
                r = 求半径(th, 井)
                if math.isfinite(r):
                    pts.append([井 + r * math.cos(th), r * math.sin(th)])
            if len(pts) > 10:
                分支.append(pts)
    else:
        pts = []
        for k in range(n):
            th = 2 * math.pi * k / n
            r = 求半径(th, None)
            if math.isfinite(r):
                pts.append([r * math.cos(th), r * math.sin(th)])
        if len(pts) > 10:
            分支.append(pts)
    return 分支


def 适配_水平集(scene: dict) -> dict:
    vm = 空视图模型(scene.get("title", "水平集与等高线"))
    a = float(scene.get("function", {}).get("a", 0.8))
    鞍点 = float(scene.get("function", {}).get("saddle", [0, 0, 0.427])[2])
    有效C = float(scene.get("level", 0.3))
    vm["副标题"] = scene.get("subtitle", "滚轮缩放 · 拖拽平移 · 双击重置")
    vm["坐标"] = _统一范围([-2.9, 2.9], [-2.9, 2.9], True)

    层 = []
    for C in scene.get("reference_levels", []):
        if abs(float(C) - 有效C) < 1e-9:
            continue
        for pts in _水平集曲线(float(C), a, 鞍点):
            层.append({"点": pts, "色": "muted", "宽": 1.1, "虚线": [4, 5], "透明度": .55})
    活动 = _水平集曲线(有效C, a, 鞍点)
    for pts in 活动:
        层.append({"点": pts, "色": "teal", "宽": 2.4, "标签": "S_C"})
    vm["图元"].append({"类型": "等高线", "层级": 层, "样式": {"色": "muted", "宽": 1.2}})

    for w in scene.get("function", {}).get("wells", []):
        vm["图元"].append({"类型": "散点", "点": [_点(w[0], w[1], f"谷底 f≈{w[2]:.2f}", "amber", 4.5)]})
    s = scene.get("function", {}).get("saddle", [0, 0, 0.427])
    vm["图元"].append({"类型": "散点", "点": [_点(s[0], s[1], f"鞍点 f≈{s[2]:.2f}", "teal", 5)]})
    vm["图元"].append(_文字(2.15, 2.55, "水平集 S_C：f(x,y)=C", "muted", 12))

    vm["过程"] = {"总步数": 100, "标签": "t=0", "末标签": "t=2π", "模式": "连续"}
    for i in range(100):
        起 = i / 100
        止 = (i + 1) / 100
        for pts in 活动:
            q = _沿线点(pts, i / 99)
            点 = _散点(_点(q[0], q[1], "r(t)" if i == 0 else "", "accent", 5.2))
            点["出现"] = {"起": 起, "止": 止}
            vm["图元"].append(点)
    vm["面板"] = [
        {"标题": "水平集读数", "行": [
            {"标签": "C", "值": f"{有效C:.3f}"},
            {"标签": "分支数", "值": str(len(_水平集曲线(有效C, a, 鞍点)))},
            {"标签": "鞍点值", "值": f"{鞍点:.3f}"},
            {"标签": "a", "值": f"{a:.3f}"},
        ]},
        {"标题": "独立核验", "行": _检查行(scene)},
    ]
    vm["说明"] = _说明(scene)
    return vm


# ---------------------------------------------------------------------------
# 最速下降
# ---------------------------------------------------------------------------
def 适配_最速下降(scene: dict) -> dict:
    vm = 空视图模型(scene.get("title", "最速下降"))
    p = scene.get("problem", {})
    l1, l2 = float(p.get("lambda1", 1.0)), float(p.get("lambda2", 3.0))
    its = scene.get("iterates", [])
    path = [[float(it["x"]), float(it["y"])] for it in its]
    all_pts = path + [[float(scene.get("start", [0, 0])[0]), float(scene.get("start", [0, 0])[1])]]
    vm["副标题"] = scene.get("subtitle", "滚轮缩放 · 拖拽平移 · 双击重置")
    vm["坐标"] = _统一范围(*_范围(all_pts, 3.0, 0.6), True)

    层 = []
    for it in its:
        C = float(it.get("f", 0))
        if C <= 0:
            continue
        rx, ry = math.sqrt(2 * C / l1), math.sqrt(2 * C / l2)
        层.append({"点": _椭圆(0, 0, rx, ry, 120), "色": "muted", "宽": 1.0, "虚线": [4, 5], "透明度": .65})
    vm["图元"].append({"类型": "等高线", "层级": 层, "样式": {"色": "muted", "宽": 1.0}})
    vm["图元"].append({"类型": "曲线", "数据": path, "样式": {"色": "accent", "宽": 2.6},
                      "出现": {"起": 0.0, "止": 1.0}, "渐进": True})
    vm["过程"] = {"总步数": max(1, len(its) - 1), "标签": "x⁰", "末标签": "x*", "模式": "步进"}

    for i, it in enumerate(its):
        x, y = float(it["x"]), float(it["y"])
        gx, gy = float(it.get("gx", 0)), float(it.get("gy", 0))
        gn = math.hypot(gx, gy)
        出现 = _出现(i, len(its))
        if gn > 1e-9:
            ux, uy = gx / gn * 0.42, gy / gn * 0.42
            箭 = _箭头(x, y, ux, uy, "grad", 1.5)
            箭["出现"] = 出现
            vm["图元"].append(箭)
        if i < len(its) - 1 and "next_x" in it:
            dx = float(it["next_x"]) - x
            dy = float(it["next_y"]) - y
            d = math.hypot(dx, dy) or 1
            tx, ty = -dy / d * 0.4, dx / d * 0.4
            vm["图元"].append({"类型": "曲线", "数据": [[x - tx, y - ty], [x + tx, y + ty]],
                              "样式": {"色": "muted", "宽": 1, "虚线": [4, 5]}, "出现": 出现})
            vm["图元"].append({"类型": "直角标记", "顶点": [x, y],
                              "边1": [gx / gn, gy / gn], "边2": [-dy / d, dx / d],
                              "样式": {"色": "muted"}, "出现": 出现})
        if i == 0:
            点 = _散点(_点(x, y, "x⁰", "ink", 5.5))
        elif i == len(its) - 1:
            点 = _散点(_点(x, y, f"x{_上标(i)}", "ink", 5.5))
        else:
            点 = _散点(_点(x, y, "", "ink", 3.8))
        点["出现"] = 出现
        vm["图元"].append(点)

    末 = its[-1] if its else {}
    vm["面板"] = [
        {"标题": "最速下降读数", "行": [
            {"标签": "κ", "值": f"{l2 / l1:.2f}"},
            {"标签": "步数", "值": str(scene.get("steps", len(its) - 1))},
            {"标签": "末点", "值": f"({float(末.get('x', 0)):.3f}, {float(末.get('y', 0)):.3f})"},
            {"标签": "末点梯度范数", "值": f"{float(末.get('gn', 0)):.3f}"},
        ]},
        {"标题": "独立核验", "行": _检查行(scene)},
    ]
    vm["说明"] = _说明(scene, "steps_text")
    return vm


# ---------------------------------------------------------------------------
# 牛顿法
# ---------------------------------------------------------------------------
def _上标(n: int) -> str:
    映射 = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
    return str(n).translate(映射)


def 适配_牛顿法(scene: dict) -> dict:
    vm = 空视图模型(scene.get("title", "牛顿法"))
    p = scene.get("problem", {})
    l1, l2 = float(p.get("lambda1", 1.0)), float(p.get("lambda2", 4.0))
    start = [float(scene.get("start", [0, 0])[0]), float(scene.get("start", [0, 0])[1])]
    sd = scene.get("sd", {})
    pts = [[float(q["x"]), float(q["y"])] for q in sd.get("points", [])]
    all_pts = pts + [start, [0.0, 0.0]]
    vm["副标题"] = scene.get("subtitle", "滚轮缩放 · 拖拽平移 · 双击重置")
    vm["坐标"] = _统一范围(*_范围(all_pts, 3.0, 0.6), True)

    层 = []
    for q in sd.get("points", []):
        C = float(q.get("f", 0))
        if C <= 0:
            continue
        rx, ry = math.sqrt(2 * C / l1), math.sqrt(2 * C / l2)
        层.append({"点": _椭圆(0, 0, rx, ry, 110), "色": "muted", "宽": 1.0, "虚线": [4, 5], "透明度": .6})
    vm["图元"].append({"类型": "等高线", "层级": 层, "样式": {"色": "muted", "宽": 1.0}})
    vm["过程"] = {"总步数": max(1, int(scene.get("sd_steps", len(pts) - 1))),
                "标签": "x⁰", "末标签": "x*", "模式": "步进"}
    if len(pts) >= 2:
        vm["图元"].append({"类型": "曲线", "数据": pts, "样式": {"色": "cyan", "宽": 2.2},
                          "出现": {"起": 0.0, "止": 1.0}, "渐进": True})
    for i, q in enumerate(pts):
        点 = _散点(_点(q[0], q[1], f"x{_上标(i)}" if i else "x⁰", "cyan", 4.0))
        点["出现"] = _出现(i, len(pts))
        vm["图元"].append(点)

    nx, ny = float(scene.get("newton", {}).get("x", 0)), float(scene.get("newton", {}).get("y", 0))
    vm["图元"].append(_箭头(start[0], start[1], nx - start[0], ny - start[1], "accent", 2.4))
    vm["图元"].append(_文字(start[0] - 1.1, start[1] + 0.25, "d_N = −Q⁻¹g", "accent", 12))
    g = scene.get("gradient", [0, 0])
    gn = math.hypot(float(g[0]), float(g[1])) or 1
    vm["图元"].append(_箭头(start[0], start[1], -float(g[0]) / gn * 1.1, -float(g[1]) / gn * 1.1, "grad", 2.0))
    vm["图元"].append(_文字(start[0] + 0.2, start[1] + 0.45, "d_SD = −g", "grad", 12))
    t = scene.get("tangent", [1, 0])
    tn = math.hypot(float(t[0]), float(t[1])) or 1
    tx, ty = float(t[0]) / tn * 0.55, float(t[1]) / tn * 0.55
    vm["图元"].append({"类型": "曲线", "数据": [[start[0] - tx, start[1] - ty], [start[0] + tx, start[1] + ty]],
                      "样式": {"色": "tan", "宽": 1.2, "虚线": [5, 5]}})
    vm["图元"].append(_散点(_点(start[0], start[1], "x⁰", "ink", 5.5)))
    vm["图元"].append(_散点(_点(0, 0, "x*", "accent", 4.5)))
    vm["面板"] = [
        {"标题": "牛顿法读数", "行": [
            {"标签": "λ₁ / λ₂", "值": f"{l1:.2f} / {l2:.2f}"},
            {"标签": "κ", "值": f"{l2 / l1:.2f}"},
            {"标签": "牛顿步数", "值": "1"},
            {"标签": "最速下降步数", "值": str(scene.get("sd_steps", len(pts) - 1))},
            {"标签": "两方向夹角", "值": f"{float(scene.get('newton', {}).get('angle_to_sd', 0)):.2f}°"},
        ]},
        {"标题": "独立核验", "行": _检查行(scene)},
    ]
    vm["说明"] = _说明(scene, "steps_text")
    return vm


# ---------------------------------------------------------------------------
# FONC
# ---------------------------------------------------------------------------
def 适配_FONC(scene: dict) -> dict:
    vm = 空视图模型(scene.get("title", "FONC 几何"))
    reg = scene.get("region", {})
    a, b = float(reg.get("a", 2.6)), float(reg.get("b", 1.9))
    obj = scene.get("objective", {})
    alpha, beta = float(obj.get("alpha", 0.5)), float(obj.get("beta", -0.1))
    vm["副标题"] = scene.get("subtitle", "滚轮缩放 · 拖拽平移 · 双击重置")
    vm["坐标"] = _统一范围([-3.6, 3.6], [-2.8, 2.8], True)

    vm["图元"].append({"类型": "多边形", "顶点": _椭圆(0, 0, a, b, 200),
                      "样式": {"填充": "rgba(73,224,194,.06)", "描边": "teal", "宽": 1.8}})
    vm["图元"].append(_文字(a - 0.35, 0.25, "Ω", "teal", 14))
    for C in scene.get("contours", []):
        pts = []
        for i in range(161):
            y = -4 + 8 * i / 160
            x = -float(C) + alpha * y + 0.5 * beta * y * y
            pts.append([x, y])
        vm["图元"].append({"类型": "曲线", "数据": pts,
                          "样式": {"色": "muted", "宽": 1.0, "虚线": [5, 5], "透明度": .65}})

    for pt in scene.get("points", []):
        x, y = [float(v) for v in pt.get("position", [0, 0])]
        色 = "cyan" if pt.get("name") == "x1" else "amber"
        C = float(pt.get("f_value", 0))
        pts = []
        for i in range(121):
            yy = y - 1.6 + 3.2 * i / 120
            xx = -C + alpha * yy + 0.5 * beta * yy * yy
            pts.append([xx, yy])
        vm["图元"].append({"类型": "曲线", "数据": pts, "样式": {"色": 色, "宽": 1.8}})

        # 可行方向锥：n_out·d ≤ 0 的半平面
        n = [float(pt["normal_out"][0]), float(pt["normal_out"][1])]
        基角 = math.atan2(n[1], n[0]) + math.pi / 2
        锥 = [[x, y]]
        for i in range(25):
            th = 基角 + math.pi * i / 24
            锥.append([x + 0.7 * math.cos(th), y + 0.7 * math.sin(th)])
        vm["图元"].append({"类型": "多边形", "顶点": 锥,
                          "样式": {"填充": "rgba(52,211,153,.12)", "描边": "ok", "宽": 1.0}})

        g = pt.get("gradient", [0, 0])
        gn = math.hypot(float(g[0]), float(g[1])) or 1
        vm["图元"].append(_箭头(x, y, float(g[0]) / gn * 0.55, float(g[1]) / gn * 0.55, "grad", 2.0))
        tg = pt.get("tangent", [1, 0])
        tn = math.hypot(float(tg[0]), float(tg[1])) or 1
        tx, ty = float(tg[0]) / tn * 0.65, float(tg[1]) / tn * 0.65
        vm["图元"].append({"类型": "曲线", "数据": [[x - tx, y - ty], [x + tx, y + ty]],
                          "样式": {"色": "muted", "宽": 1.0, "虚线": [4, 5]}})
        if pt.get("name") == "x1" and pt.get("d"):
            d = pt["d"]
            dn = math.hypot(float(d[0]), float(d[1])) or 1
            vm["图元"].append(_箭头(x, y, float(d[0]) / dn * 0.55, float(d[1]) / dn * 0.55, "ok", 2.0))
            vm["图元"].append(_文字(x + float(d[0]) / dn * 0.6, y + float(d[1]) / dn * 0.6, "d₁", "ok", 12))
        vm["图元"].append(_散点(_点(x, y, pt.get("label", pt.get("name", "")), 色, 6)))

    x1 = next((p for p in scene.get("points", []) if p.get("name") == "x1"), {})
    x2 = next((p for p in scene.get("points", []) if p.get("name") == "x2"), {})
    if x1.get("position"):
        px, py = [float(v) for v in x1["position"]]
        vm["过程"] = {"总步数": 100, "标签": "0°", "末标签": "360°", "模式": "连续"}
        for i in range(100):
            th = 2 * math.pi * i / 100
            箭 = _箭头(px, py, 0.7 * math.cos(th), 0.7 * math.sin(th), "ok", 1.8)
            箭["出现"] = {"起": i / 100, "止": (i + 1) / 100}
            vm["图元"].append(箭)
    vm["面板"] = [
        {"标题": "FONC 判定", "行": [
            {"标签": "x₁ 满足 FONC", "值": str(x1.get("fonc"))},
            {"标签": "x₂ 满足 FONC", "值": str(x2.get("fonc"))},
            {"标签": "x₁ min⟨∇f,d⟩", "值": f"{float(x1.get('min_dot', 0)):.4f}"},
            {"标签": "x₂ min⟨∇f,d⟩", "值": f"{float(x2.get('min_dot', 0)):.1e}"},
            {"标签": "α（相切）", "值": f"{alpha:.4f}"},
        ]},
        {"标题": "独立核验", "行": _检查行(scene)},
    ]
    vm["说明"] = _说明(scene)
    return vm


# ---------------------------------------------------------------------------
# 线性变换
# ---------------------------------------------------------------------------
def 适配_线性变换(scene: dict) -> dict:
    M = scene.get("matrix", [[1.0, 0.0], [0.0, 1.0]])
    a, b = float(M[0][0]), float(M[0][1])
    c, d = float(M[1][0]), float(M[1][1])
    pts = [[float(p[0]), float(p[1])] for p in scene.get("sample_points", [])]

    def 变换(p: list[float]) -> list[float]:
        return [a * p[0] + b * p[1], c * p[0] + d * p[1]]

    像 = [变换(p) for p in pts]
    e1, e2 = [a, c], [b, d]
    全部 = [[0.0, 0.0]] + pts + 像 + [e1, e2]

    xs = [p[0] for p in 全部]
    ys = [p[1] for p in 全部]
    if max(xs) - min(xs) < 0.6:
        mid = (max(xs) + min(xs)) / 2
        xr = [mid - 0.8, mid + 0.8]
    else:
        m = (max(xs) - min(xs)) * 0.15
        xr = [min(xs) - m, max(xs) + m]
    if max(ys) - min(ys) < 0.6:
        mid = (max(ys) + min(ys)) / 2
        yr = [mid - 0.8, mid + 0.8]
    else:
        m = (max(ys) - min(ys)) * 0.15
        yr = [min(ys) - m, max(ys) + m]

    vm = 空视图模型(scene.get("title", "线性变换"))
    vm["副标题"] = scene.get("subtitle", "滚轮缩放 · 拖拽平移")
    vm["坐标"] = _统一范围(xr, yr, True)

    原点 = _点(0, 0, "O", "muted", 3.2)
    原像点 = [_点(p[0], p[1], "原像", "dim", 4.5) for p in pts]
    像点 = [_点(q[0], q[1], "像", "accent", 5.5) for q in 像]
    vm["图元"].append(_散点(原点, *原像点))
    vm["图元"].append(_散点(*像点))
    for p, q in zip(pts, 像):
        vm["图元"].append({"类型": "曲线", "数据": [p, q],
                          "样式": {"色": "muted", "宽": 1.0, "虚线": [4, 4]}})
    for 元 in (_箭头(0, 0, e1[0], e1[1], "accent", 2.0),
               _箭头(0, 0, e2[0], e2[1], "teal", 2.0),
               _文字(e1[0] * 1.06, e1[1] * 1.06, "A·e₁", "accent", 12),
               _文字(e2[0] * 1.06, e2[1] * 1.06, "A·e₂", "teal", 12)):
        元["出现"] = {"起": 0.98, "止": 1.0}
        vm["图元"].append(元)

    vm["过程"] = {"总步数": 100, "标签": "I", "末标签": "M", "模式": "连续"}
    for i in range(100):
        t = i / 99
        起, 止 = i / 100, (i + 1) / 100
        for p in pts:
            q = [(1 - t) * p[0] + t * (a * p[0] + b * p[1]),
                 (1 - t) * p[1] + t * (c * p[0] + d * p[1])]
            点 = _散点(_点(q[0], q[1], "", "accent", 4.0))
            点["出现"] = {"起": 起, "止": 止}
            vm["图元"].append(点)
        箭1 = _箭头(0, 0, (1 - t) + t * a, t * c, "muted", 1.2)
        箭1["出现"] = {"起": 起, "止": 止}
        箭2 = _箭头(0, 0, t * b, (1 - t) + t * d, "muted", 1.2)
        箭2["出现"] = {"起": 起, "止": 止}
        vm["图元"].append(箭1)
        vm["图元"].append(箭2)

    det = a * d - b * c
    vm["面板"] = [
        {"标题": "矩阵与行列式", "行": [
            {"标签": "a, b", "值": f"{a:.4f}, {b:.4f}"},
            {"标签": "c, d", "值": f"{c:.4f}, {d:.4f}"},
            {"标签": "det(A)", "值": f"{det:.4f}"},
            {"标签": "迹", "值": f"{a + d:.4f}"},
            {"标签": "面积缩放", "值": f"{abs(det):.4f}"},
            {"标签": "定向", "值": "保持" if det > 0 else ("翻转" if det < 0 else "退化")},
        ]},
        {"标题": "独立核验", "行": [
            {"标签": x.get("name", ""), "值": str(x.get("value", x.get("status", "")))}
            for x in scene.get("invariants", [])
        ]},
    ]
    return vm


# ---------------------------------------------------------------------------
# 集合
# ---------------------------------------------------------------------------
def 适配_集合(scene: dict) -> dict:
    vm = 空视图模型(scene.get("title", "集合可视化"), 900, 560)
    vm["副标题"] = scene.get("subtitle", "滚轮缩放 · 拖拽平移")
    vm["坐标"] = {"x": [0, 900], "y": [0, 560], "等比例": False, "网格": {"主": False}}
    sets = scene.get("sets", [])
    图 = scene.get("diagram", "venn")

    if 图 == "venn":
        位置 = [ (320, 280), (560, 280), (440, 420) ]
        for i, s in enumerate(sets[:3]):
            cx, cy = 位置[i]
            r = 145
            vm["图元"].append({"类型": "多边形", "顶点": _椭圆(cx, cy, r, r, 120),
                              "样式": {"填充": "rgba(89,227,255,.06)", "描边": "cyan", "宽": 1.8}})
            vm["图元"].append(_文字(cx - r + 18, cy - r + 22, str(s.get("name", "")), "cyan", 14))
            for j, e in enumerate(s.get("elements", [])):
                角 = 2 * math.pi * j / max(1, len(s.get("elements", [])))
                vm["图元"].append(_散点(_点(cx + 0.55 * r * math.cos(角), cy + 0.55 * r * math.sin(角), str(e), "ink", 3.2)))
    elif 图 == "product":
        A = sets[0].get("elements", []) if sets else []
        B = sets[1].get("elements", []) if len(sets) > 1 else []
        for i, a in enumerate(A):
            for j, b in enumerate(B):
                x, y = 220 + j * 120, 440 - i * 100
                vm["图元"].append(_散点(_点(x, y, f"({a},{b})", "accent", 4)))
        vm["图元"].append(_文字(180, 500, str(sets[0].get("name", "A")) if sets else "A", "cyan", 13))
        vm["图元"].append(_文字(200, 160, str(sets[1].get("name", "B")) if len(sets) > 1 else "B", "teal", 13))
    elif 图 == "relation":
        A = sets[0].get("elements", []) if sets else []
        B = sets[1].get("elements", []) if len(sets) > 1 else []
        for i, a in enumerate(A):
            x, y = 200, 420 - i * 90
            vm["图元"].append(_散点(_点(x, y, str(a), "cyan", 5)))
        for j, b in enumerate(B):
            x, y = 700, 420 - j * 90
            vm["图元"].append(_散点(_点(x, y, str(b), "teal", 5)))
        for a, b in scene.get("relation", []):
            ia = A.index(a) if a in A else 0
            ib = B.index(b) if b in B else 0
            vm["图元"].append(_箭头(220, 420 - ia * 90, 460, (420 - ib * 90) - (420 - ia * 90), "accent", 1.4))
    elif 图 == "lattice":
        元素 = sets[0].get("elements", []) if sets else []
        for i, e in enumerate(scene.get("result", [])):
            层 = str(e).count(",") + (0 if str(e) == "∅" else 1)
            x = 120 + (i % 8) * 95
            y = 480 - 层 * 90
            vm["图元"].append(_散点(_点(x, y, str(e), "accent", 3.2)))
    elif 图 == "numberline":
        vm["图元"].append({"类型": "曲线", "数据": [[80, 300], [820, 300]], "样式": {"色": "muted", "宽": 1.5}})
        for i, e in enumerate(scene.get("universe", [])):
            x = 100 + i * 70
            vm["图元"].append(_散点(_点(x, 300, str(e), "accent", 4)))
    else:
        for i, s in enumerate(sets):
            x, y = 200 + i * 230, 300
            vm["图元"].append(_文字(x, y, f"{s.get('name','')} = {{{', '.join(map(str, s.get('elements', [])))}}}", "ink", 13))

    vm["图元"].append(_文字(450, 55, str(scene.get("expression", "")), "accent", 16, "center"))
    vm["图元"].append(_文字(450, 520, "结果：" + str(scene.get("result_display", "")), "ink", 13, "center"))
    vm["面板"] = [
        {"标题": "集合读数", "行": [
            {"标签": "运算", "值": str(scene.get("operation", ""))},
            {"标签": "表达式", "值": str(scene.get("expression", ""))},
            {"标签": "结果", "值": str(scene.get("result_display", ""))},
        ]},
        {"标题": "独立核验", "行": _检查行(scene)},
    ]
    vm["说明"] = _说明(scene)
    return vm


# ---------------------------------------------------------------------------
# 数学分析：导数 = 割线趋于切线
# ---------------------------------------------------------------------------
def 导数f(a: float, b: float, x: float) -> float:
    return a * x ** 3 + b * x


def 导数df(a: float, b: float, x: float) -> float:
    return 3 * a * x ** 2 + b


def 割线斜率(a: float, b: float, x0: float, h: float) -> float:
    return (导数f(a, b, x0 + h) - 导数f(a, b, x0)) / h


def 适配_导数切线(scene: dict) -> dict:
    func = scene.get("function", {})
    a, b = float(func.get("a", 1.0)), float(func.get("b", -3.0))
    dom = scene.get("domain", {})
    xmin, xmax = float(dom.get("xmin", -2.5)), float(dom.get("xmax", 2.5))
    ymin, ymax = float(dom.get("ymin", -4.5)), float(dom.get("ymax", 4.5))
    x0 = float(scene.get("x0", 1.0))
    hMax, hMin = float(scene.get("hMax", 1.0)), float(scene.get("hMin", 0.01))
    f0, df = 导数f(a, b, x0), 导数df(a, b, x0)

    vm = 空视图模型(scene.get("title", "导数：割线趋于切线"))
    vm["副标题"] = "拖动进度条：h 从 1 变到 0，割线逐渐变成切线"
    vm["坐标"] = _统一范围([xmin, xmax], [ymin, ymax], True)

    fpts = [[xmin + (xmax - xmin) * i / 300, 导数f(a, b, xmin + (xmax - xmin) * i / 300)]
            for i in range(301)]
    vm["图元"].append({"类型": "曲线", "数据": fpts, "样式": {"色": "accent", "宽": 2.4}})
    vm["图元"].append({"类型": "曲线", "数据": [[xmin, f0 + df * (xmin - x0)],
                                              [xmax, f0 + df * (xmax - x0)]],
                      "样式": {"色": "grad", "宽": 1.5, "虚线": [6, 5]}})
    vm["图元"].append({"类型": "散点", "点": [_点(x0, f0, "x₀", "ink", 5.5)]})
    vm["图元"].append(_文字(x0 + 0.35, f0 + 0.4, "切线", "grad", 12))
    vm["过程"] = {"总步数": 100, "标签": "h = 1.000", "末标签": "h → 0", "模式": "连续"}

    for i in range(100):
        t = i / 99
        h = hMax * (hMin / hMax) ** t
        k = 割线斜率(a, b, x0, h)
        x1, y1 = x0 + h, 导数f(a, b, x0 + h)
        win = {"起": i / 100, "止": (i + 1) / 100}
        sec = [[xmin, f0 + k * (xmin - x0)], [xmax, f0 + k * (xmax - x0)]]
        vm["图元"].append({"类型": "曲线", "数据": sec, "样式": {"色": "muted", "宽": 1.6}, "出现": win})
        vm["图元"].append(_散点(_点(x1, y1, "x₀+h", "muted", 4.2)))
        vm["图元"][-1]["出现"] = win
        txt = _文字(xmin + 0.04 * (xmax - xmin), ymax - 0.06 * (ymax - ymin),
                    f"h = {h:.4f}，割线斜率 = {k:.4f}，切线斜率 = {df:.4f}", "ink", 11)
        txt["出现"] = win
        vm["图元"].append(txt)
        lab = _文字(x1 + 0.06, y1 + 0.28, "割线", "muted", 12)
        lab["出现"] = win
        vm["图元"].append(lab)

    vm["面板"] = [
        {"标题": "导数读数", "行": [
            {"标签": "f(x₀)", "值": f"{f0:.4f}"},
            {"标签": "f′(x₀)", "值": f"{df:.4f}"},
            {"标签": "h = 1 割线斜率", "值": f"{割线斜率(a, b, x0, 1.0):.4f}"},
            {"标签": "h = 0.01 割线斜率", "值": f"{割线斜率(a, b, x0, 0.01):.4f}"},
        ]},
    ]
    return vm


# ---------------------------------------------------------------------------
# 高等代数：特征值与特征向量
# ---------------------------------------------------------------------------
def 特征分解(matrix: list[list[float]]) -> tuple[float, float, float, float, list[float], list[float]]:
    a, b = float(matrix[0][0]), float(matrix[0][1])
    c, d = float(matrix[1][0]), float(matrix[1][1])
    tr, det = a + d, a * d - b * c
    disc = tr * tr - 4 * det
    if disc < 0:
        raise ValueError("只支持实特征值（判别式 < 0）")
    r = disc ** 0.5
    l1, l2 = (tr - r) / 2, (tr + r) / 2
    vectors = []
    for lam in (l1, l2):
        vx, vy = d - lam, -c
        if abs(vx) + abs(vy) < 1e-12:
            vx, vy = -b, a - lam
        n = (vx * vx + vy * vy) ** 0.5 or 1.0
        vx, vy = vx / n, vy / n
        if vx < -1e-12 or (abs(vx) <= 1e-12 and vy < 0):
            vx, vy = -vx, -vy
        vectors.append([vx, vy])
    return tr, det, l1, l2, vectors[0], vectors[1]


def 适配_特征向量(scene: dict) -> dict:
    m = scene.get("matrix", [[2.0, 1.0], [1.0, 2.0]])
    tr, det, l1, l2, v1, v2 = 特征分解(m)
    seg = int(scene.get("circleSegments", 160))
    vm = 空视图模型(scene.get("title", "特征值与特征向量"))
    vm["副标题"] = "拖动进度：单位圆在 M(t) 下变成椭圆；只有特征方向只拉伸、不转向"
    lim = max(1.0, abs(l1), abs(l2)) * 1.35
    vm["坐标"] = _统一范围([-lim, lim], [-lim, lim], True)
    unit = _椭圆(0, 0, 1, 1, seg)
    vm["图元"].append({"类型": "曲线", "数据": unit, "样式": {"色": "muted", "宽": 1.1, "虚线": [4, 5]}})
    vm["过程"] = {"总步数": 100, "标签": "A = I", "末标签": "A = 目标矩阵", "模式": "连续"}
    a, b, c, d = float(m[0][0]), float(m[0][1]), float(m[1][0]), float(m[1][1])
    for k in range(100):
        t = k / 99
        img = []
        for x, y in unit:
            mx = (1 - t) * x + t * (a * x + b * y)
            my = (1 - t) * y + t * (c * x + d * y)
            img.append([mx, my])
        vm["图元"].append({"类型": "曲线", "数据": img, "样式": {"色": "accent", "宽": 2.4},
                          "出现": {"起": k / 100, "止": (k + 1) / 100}})
    for vec, lam, color in ((v1, l1, "x1"), (v2, l2, "x2")):
        vm["图元"].append(_箭头(0, 0, vec[0] * lam, vec[1] * lam, color, 2.2))
        vm["图元"].append(_文字(vec[0] * lam * 1.08, vec[1] * lam * 1.08,
                               f"λ = {lam:.3f}", color, 12))
    vm["图元"].append({"类型": "散点", "点": [_点(0, 0, "O", "ink", 3.5)]})
    vm["面板"] = [
        {"标题": "特征分解", "行": [
            {"标签": "tr", "值": f"{tr:.4f}"},
            {"标签": "det", "值": f"{det:.4f}"},
            {"标签": "λ₁", "值": f"{l1:.4f}"},
            {"标签": "λ₂", "值": f"{l2:.4f}"},
            {"标签": "v₁", "值": f"({v1[0]:.4f}, {v1[1]:.4f})"},
            {"标签": "v₂", "值": f"({v2[0]:.4f}, {v2[1]:.4f})"},
        ]},
    ]
    return vm


# ---------------------------------------------------------------------------
# 常微分方程：向量场与相轨线
# ---------------------------------------------------------------------------
def 向量场分类(tr: float, det: float, disc: float) -> str:
    if disc < 0:
        return "稳定焦点" if tr < 0 else ("不稳定焦点" if tr > 0 else "中心")
    if det < 0:
        return "鞍点"
    return "稳定结点" if tr < 0 else ("不稳定结点" if tr > 0 else "退化结点")


def rk4轨线(A: list[list[float]], p: list[float], duration: float, step: float) -> list[list[float]]:
    a, b, c, d = A[0][0], A[0][1], A[1][0], A[1][1]
    f = lambda q: [a * q[0] + b * q[1], c * q[0] + d * q[1]]
    x, y = float(p[0]), float(p[1])
    pts = [[x, y]]
    for _ in range(max(1, int(duration / step))):
        k1 = f([x, y])
        k2 = f([x + step * k1[0] / 2, y + step * k1[1] / 2])
        k3 = f([x + step * k2[0] / 2, y + step * k2[1] / 2])
        k4 = f([x + step * k3[0], y + step * k3[1]])
        x += step * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]) / 6
        y += step * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]) / 6
        pts.append([x, y])
    return pts


def 适配_向量场(scene: dict) -> dict:
    system = scene.get("system", {})
    A = system.get("matrix", [[0.0, 1.0], [-1.0, -0.4]])
    a, b, c, d = float(A[0][0]), float(A[0][1]), float(A[1][0]), float(A[1][1])
    tr, det = a + d, a * d - b * c
    disc = tr * tr - 4 * det
    re = tr / 2
    im = math.sqrt(-disc) / 2 if disc < 0 else 0.0
    kind = 向量场分类(tr, det, disc)
    dom = scene.get("domain", {})
    xmin, xmax = float(dom.get("xmin", -3.0)), float(dom.get("xmax", 3.0))
    ymin, ymax = float(dom.get("ymin", -3.0)), float(dom.get("ymax", 3.0))
    grid = int(scene.get("grid", 13))
    duration, step = float(scene.get("duration", 12.0)), float(scene.get("step", 0.02))
    vm = 空视图模型(scene.get("title", "向量场与相轨线"))
    vm["副标题"] = "拖动进度：轨线沿向量场方向走；颜色表示不同初值"
    vm["坐标"] = _统一范围([xmin, xmax], [ymin, ymax], True)

    for i in range(grid):
        x = xmin + (xmax - xmin) * i / (grid - 1)
        for j in range(grid):
            y = ymin + (ymax - ymin) * j / (grid - 1)
            vx, vy = a * x + b * y, c * x + d * y
            n = math.hypot(vx, vy)
            if n < 1e-9:
                continue
            vm["图元"].append(_箭头(x, y, 0.28 * vx / n, 0.28 * vy / n, "muted", 1.0))
    vm["过程"] = {"总步数": 100, "标签": "t = 0", "末标签": "t = 12", "模式": "连续"}
    colors = ["accent", "x1", "x2"]
    for i, p in enumerate(scene.get("initialPoints", [])):
        pts = rk4轨线(A, p, duration, step)
        vm["图元"].append({"类型": "曲线", "数据": pts,
                          "样式": {"色": colors[i % len(colors)], "宽": 2.0},
                          "出现": {"起": 0.0, "止": 1.0}, "渐进": True})
        vm["图元"].append(_散点(_点(float(p[0]), float(p[1]), "x⁰", "ink", 4.5)))
    vm["图元"].append(_散点(_点(0, 0, "平衡点", "ok", 5.0)))
    vm["面板"] = [
        {"标题": "线性系统", "行": [
            {"标签": "tr", "值": f"{tr:.4f}"},
            {"标签": "det", "值": f"{det:.4f}"},
            {"标签": "λ", "值": f"{re:.4f} ± {im:.4f}i"},
            {"标签": "类型", "值": kind},
        ]},
    ]
    return vm


# ---------------------------------------------------------------------------
# 复变函数：保角映射 z²
# ---------------------------------------------------------------------------
def 复幂(z: complex, p: float) -> complex:
    return z ** p


def 适配_保角映射(scene: dict) -> dict:
    p = float(scene.get("map", {}).get("power", 2))
    dom = scene.get("domain", {})
    radius = float(dom.get("radius", 1.6))
    tmin, tmax = float(dom.get("thetaMin", 0.0)), float(dom.get("thetaMax", 2 * math.pi))
    grid = int(scene.get("grid", 9))
    vm = 空视图模型(scene.get("title", "保角映射 z²"))
    vm["副标题"] = "拖动进度：w = z^(1+t)，网格被掰弯，但交点处两线仍正交"
    lim = max(radius, radius ** p) * 1.18
    vm["坐标"] = _统一范围([-lim, lim], [-lim, lim], True)

    def 圆点(r: float, power: float) -> list[list[float]]:
        rr = r ** power
        return [[rr * math.cos(power * tmin + (tmax - tmin) * power * i / 24),
                 rr * math.sin(power * tmin + (tmax - tmin) * power * i / 24)] for i in range(25)]

    def 射线点(theta: float, power: float) -> list[list[float]]:
        return [[(radius * i / 12) ** power * math.cos(power * theta),
                 (radius * i / 12) ** power * math.sin(power * theta)] for i in range(13)]

    for i in range(grid):
        vm["图元"].append({"类型": "曲线", "数据": 圆点(radius * (i + 1) / grid, 1.0),
                          "样式": {"色": "muted", "宽": 1.0, "虚线": [4, 5]}})
    for j in range(grid):
        theta = tmin + (tmax - tmin) * j / grid
        vm["图元"].append({"类型": "曲线", "数据": 射线点(theta, 1.0),
                          "样式": {"色": "muted", "宽": 1.0, "虚线": [4, 5]}})

    vm["过程"] = {"总步数": 100, "标签": "w = z", "末标签": "w = z²", "模式": "连续"}
    for k in range(20):
        t = k / 19
        power = 1 + t
        win = {"起": k / 20, "止": (k + 1) / 20}
        for i in range(grid):
            e = {"类型": "曲线", "数据": 圆点(radius * (i + 1) / grid, power),
                 "样式": {"色": "accent", "宽": 1.8}, "出现": win}
            vm["图元"].append(e)
        for j in range(grid):
            theta = tmin + (tmax - tmin) * j / grid
            e = {"类型": "曲线", "数据": 射线点(theta, power),
                 "样式": {"色": "accent", "宽": 1.8}, "出现": win}
            vm["图元"].append(e)

    vm["图元"].append({"类型": "散点", "点": [_点(0, 0, "临界点 z=0", "bad", 5.0)]})
    vm["图元"].append(_文字(-lim * 0.9, -lim * 0.9,
                           f"角度放大 {p:g} 倍；交点处两线夹角仍为 90°", "ink", 11))
    vm["面板"] = [
        {"标题": "保角映射", "行": [
            {"标签": "映射", "值": f"w = z^{p:g}"},
            {"标签": "保角性", "值": "是（z=0 除外）"},
            {"标签": "临界点", "值": "z = 0"},
        ]},
    ]
    return vm


# ---------------------------------------------------------------------------
# 概率论与数理统计：中心极限定理
# ---------------------------------------------------------------------------
def 标准正态(z: float) -> float:
    return math.exp(-z * z / 2) / math.sqrt(2 * math.pi)


def 适配_中心极限(scene: dict) -> dict:
    import random
    dist = scene.get("distribution", {})
    a, b = float(dist.get("a", 0.0)), float(dist.get("b", 1.0))
    frames = [int(n) for n in scene.get("nFrames", [1, 2, 3, 5, 8, 12, 20, 30])]
    samples = int(scene.get("samples", 4000))
    bins = int(scene.get("bins", 24))
    seed = int(scene.get("seed", 20261124))
    mu = (a + b) / 2
    sigma = (b - a) / math.sqrt(12)
    maxN = max(frames)
    rng = random.Random(seed)
    data = [rng.uniform(a, b) for _ in range(samples * maxN)]

    hist = []
    for n in frames:
        counts = [0] * bins
        for g in range(samples):
            s = sum(data[g * maxN:g * maxN + n])
            z = (s - n * mu) / (sigma * math.sqrt(n))
            if -4 <= z < 4:
                idx = min(bins - 1, int((z + 4) / 8 * bins))
                counts[idx] += 1
        hist.append(counts)
    maxCount = max(max(c) for c in hist) or 1
    normalMax = 标准正态(0.0) * samples * (8 / bins)
    maxY = max(maxCount, normalMax) * 1.15

    vm = 空视图模型(scene.get("title", "中心极限定理"))
    vm["副标题"] = "拖动进度：n 越大，标准化和的直方图越接近标准正态"
    vm["坐标"] = {"x": [-4.2, 4.2], "y": [0, maxY], "等比例": False,
                "网格": {"主": True, "次": False}}
    vm["过程"] = {"总步数": len(frames) - 1, "标签": f"n = {frames[0]}",
                "末标签": f"n = {frames[-1]}", "模式": "步进"}
    for k, counts in enumerate(hist):
        win = {"起": min(1.0, k / max(1, len(frames) - 1)),
               "止": min(1.0, (k + 1) / max(1, len(frames) - 1))}
        for bi, c in enumerate(counts):
            if c <= 0:
                continue
            x0 = -4 + 8 * bi / bins
            x1 = -4 + 8 * (bi + 1) / bins
            vm["图元"].append({"类型": "多边形",
                              "顶点": [[x0, 0], [x1, 0], [x1, c], [x0, c]],
                              "样式": {"填充": "accent", "描边": "accent", "宽": 0.5},
                              "出现": win})
        txt = _文字(-3.85, maxY * 0.92,
                    f"n = {frames[k]}，样本数 {samples}，标准化后 (Sₙ − nμ)/(σ√n)", "ink", 11)
        txt["出现"] = win
        vm["图元"].append(txt)
    curve = [[-4 + 8 * i / 160, 标准正态(-4 + 8 * i / 160) * samples * (8 / bins)]
             for i in range(161)]
    vm["图元"].append({"类型": "曲线", "数据": curve, "样式": {"色": "grad", "宽": 2.2}})
    vm["面板"] = [
        {"标题": "中心极限定理", "行": [
            {"标签": "分布", "值": f"U({a:g}, {b:g})"},
            {"标签": "μ", "值": f"{mu:.4f}"},
            {"标签": "σ", "值": f"{sigma:.6f}"},
            {"标签": "当前 n", "值": str(frames[-1])},
            {"标签": "极限分布", "值": "N(0, 1)"},
        ]},
    ]
    return vm


# ---------------------------------------------------------------------------
# 分派
# ---------------------------------------------------------------------------
_分派 = {
    "level_set_geometry": 适配_水平集,
    "steepest_descent_path": 适配_最速下降,
    "newton_quadratic": 适配_牛顿法,
    "optimization_fonc_geometry": 适配_FONC,
    "set_theory_visualization": 适配_集合,
    "linear_transform_2d": 适配_线性变换,
    "derivative_tangent": 适配_导数切线,
    "eigen_directions": 适配_特征向量,
    "ode_vector_field": 适配_向量场,
    "complex_conformal_map": 适配_保角映射,
    "central_limit_theorem": 适配_中心极限,
}


def 适配场景(scene: dict) -> dict | None:
    """按 scene["type"] 分派；未覆盖返回 None。"""
    fn = _分派.get(scene.get("type"))
    return fn(scene) if fn else None
