"""三维场景 → 三维视图模型的适配层。"""
from __future__ import annotations

import math
from typing import Any

from 预设曲面 import 求值, 生成网格, 曲面名称


def _骨架(标题: str, 宽: int = 900, 高: int = 620) -> dict:
    return {
        "type": "view_model_3d",
        "title": 标题,
        "canvas": {"宽": 宽, "高": 高},
        "相机": {"方位角": 45, "仰角": 25, "距离": 4.0, "投影": "透视"},
        "图元": [],
        "面板": [],
        "说明": [],
    }


def _说明(scene: dict) -> list[dict]:
    return [{"标题": s.get("title", ""), "内容": s.get("body", "")} for s in scene.get("steps", [])]


def 适配_拓扑曲面(scene: dict) -> dict:
    surfaces = scene.get("surfaces", {})
    键 = scene.get("default") or next(iter(surfaces), None)
    if not 键 or 键 not in surfaces:
        raise ValueError("拓扑曲面场景缺少 default 或 surfaces")
    s = surfaces[键]
    名称 = 曲面名称(s.get("kind", 键))
    参数 = {k: float(s[k]) for k in ("R", "r", "w", "radius") if k in s}
    网格 = 生成网格(名称, 参数, s.get("uSegments"), s.get("vSegments"))
    vm = _骨架(scene.get("title", s.get("label", 名称)))
    vm["副标题"] = scene.get("subtitle", "拖拽旋转 · 滚轮缩放")
    vm["图元"].append({
        "类型": "三角面片", "顶点": 网格["顶点"], "索引": 网格["索引"],
        "样式": {"色": s.get("color", "#59e3ff"), "描边": True},
    })
    v = math.pi / 2 if s.get("kind") == "sphere" else 0.0
    曲线 = [求值(名称, 2 * math.pi * i / 120, v, 参数) for i in range(121)]
    vm["图元"].append({"类型": "三维曲线", "数据": 曲线,
                      "样式": {"色": "muted", "宽": 1.4}})
    vm["过程"] = {"总步数": 100, "标签": "0", "末标签": "2π", "模式": "连续"}
    for i in range(100):
        p = 求值(名称, 2 * math.pi * i / 99, v, 参数)
        点 = {"类型": "三维散点", "点": [{"位置": [float(x) for x in p], "标签": "", "色": "accent", "半径": 4.5}]}
        点["出现"] = {"起": i / 100, "止": (i + 1) / 100}
        vm["图元"].append(点)
    facts = s.get("facts", {})
    vm["面板"] = [
        {"标题": s.get("label", 名称), "行": [
            {"标签": "χ", "值": str(facts.get("chi", "—"))},
            {"标签": "可定向", "值": str(facts.get("orientable", "—"))},
            {"标签": "边界数", "值": str(facts.get("boundary", "—"))},
            {"标签": "亏格", "值": str(facts.get("genus", "—"))},
        ]},
        {"标题": "说明", "行": [
            {"标签": "曲面", "值": s.get("description", "")},
            {"标签": "注意", "值": scene.get("notes", "")},
        ]},
    ]
    vm["说明"] = [{"标题": s.get("label", 名称), "内容": s.get("caption", "")}]
    return vm


def 适配_微分几何(scene: dict) -> dict:
    fam = scene.get("family", {})
    名称 = "螺旋面-悬链面族"
    t = 0.5
    参数 = {"t": t}
    网格 = 生成网格(名称, 参数, fam.get("uSegments"), fam.get("vSegments"))
    vm = _骨架(scene.get("title", "螺旋面 ↔ 悬链面"))
    vm["副标题"] = scene.get("subtitle", "拖拽旋转 · 滚轮缩放")
    vm["图元"].append({
        "类型": "三角面片", "顶点": 网格["顶点"], "索引": 网格["索引"],
        "样式": {"色": scene.get("colors", {}).get("helicoid", "#59e3ff"), "描边": False},
    })
    v = float(scene.get("curveV", 0.7))
    u0 = float(scene.get("curveUMin", -2.8))
    u1 = float(scene.get("curveUMax", 2.8))
    曲线 = []
    for i in range(161):
        u = u0 + (u1 - u0) * i / 160
        曲线.append([float(x) for x in 求值(名称, u, v, 参数)])
    vm["图元"].append({"类型": "三维曲线", "数据": 曲线, "样式": {"色": "accent", "宽": 2.2}})
    vm["过程"] = {"总步数": 100, "标签": "u=uMin", "末标签": "u=uMax", "模式": "连续"}
    for i in range(100):
        u = u0 + (u1 - u0) * i / 99
        q = 求值(名称, u, v, 参数)
        点 = {"类型": "三维散点", "点": [{"位置": [float(x) for x in q], "标签": "", "色": "accent", "半径": 4.0}]}
        点["出现"] = {"起": i / 100, "止": (i + 1) / 100}
        vm["图元"].append(点)
    sp = scene.get("samplePoint", {})
    if sp:
        p = 求值(名称, float(sp.get("u", 0)), float(sp.get("v", 0)), 参数)
        vm["图元"].append({"类型": "三维散点", "点": [
            {"位置": [float(x) for x in p], "标签": "p", "色": "accent", "半径": 4.5}
        ]})
    exp = scene.get("expected", {})
    vm["面板"] = [
        {"标题": "第一基本形式（数值）", "行": [
            {"标签": "E", "值": f"{float(exp.get('E', 0)):.4f}"},
            {"标签": "F", "值": f"{float(exp.get('F', 0)):.1e}"},
            {"标签": "G", "值": f"{float(exp.get('G', 0)):.4f}"},
            {"标签": "H", "值": f"{float(exp.get('H', 0)):.1e}"},
            {"标签": "曲线长度", "值": f"{float(exp.get('curveLength0', 0)):.4f}"},
            {"标签": "t", "值": f"{t:.2f}（0=螺旋面，1=悬链面）"},
        ]},
    ]
    vm["说明"] = _说明(scene)
    return vm


def 适配_黎曼几何(scene: dict) -> dict:
    R = float(scene.get("radius", 1.0))
    θ = math.radians(float(scene.get("latitude_deg", 45.0)))
    网格 = 生成网格("球面", {"radius": R}, 56, 32)
    vm = _骨架(scene.get("title", "黎曼几何：平行移动与 Holonomy"))
    vm["副标题"] = scene.get("subtitle", "拖拽旋转 · 滚轮缩放")
    vm["图元"].append({
        "类型": "三角面片", "顶点": 网格["顶点"], "索引": 网格["索引"],
        "样式": {"色": "#3d7fa6", "描边": False},
    })
    纬线 = []
    圈 = R * math.cos(θ)
    高 = R * math.sin(θ)
    for i in range(181):
        φ = 2 * math.pi * i / 180
        纬线.append([圈 * math.cos(φ), 圈 * math.sin(φ), 高])
    vm["图元"].append({"类型": "三维曲线", "数据": 纬线, "样式": {"色": "amber", "宽": 2.2}})

    P = [圈, 0.0, 高]
    eφ = [0.0, 1.0, 0.0]
    eθ = [-math.sin(θ), 0.0, math.cos(θ)]
    h = float(scene.get("expected", {}).get("holonomy_rad", 2 * math.pi * (1 - math.cos(θ))))
    v1 = [math.cos(h) * eφ[i] + math.sin(h) * eθ[i] for i in range(3)]
    箭头长 = 0.35 * R
    vm["图元"].append({"类型": "三维箭头", "起点": P,
                      "终点": [P[i] + eφ[i] * 箭头长 for i in range(3)],
                      "样式": {"色": "cyan", "宽": 2.2, "头": 10}})
    vm["图元"].append({"类型": "三维箭头", "起点": P,
                      "终点": [P[i] + v1[i] * 箭头长 for i in range(3)],
                      "样式": {"色": "accent", "宽": 2.2, "头": 10}})
    vm["图元"].append({"类型": "三维散点", "点": [
        {"位置": P, "标签": "平行移动起点", "色": "cyan", "半径": 4.5}
    ]})
    vm["过程"] = {"总步数": 100, "标签": "0°", "末标签": "360°", "模式": "连续"}
    for i in range(100):
        φ = 2 * math.pi * i / 99
        点 = [圈 * math.cos(φ), 圈 * math.sin(φ), 高]
        eφφ = [-math.sin(φ), math.cos(φ), 0.0]
        eθφ = [-math.sin(θ) * math.cos(φ), -math.sin(θ) * math.sin(φ), math.cos(θ)]
        ang = h * i / 99
        vv = [math.cos(ang) * eφφ[j] + math.sin(ang) * eθφ[j] for j in range(3)]
        箭 = {"类型": "三维箭头", "起点": 点,
              "终点": [点[j] + vv[j] * 箭头长 * .7 for j in range(3)],
              "样式": {"色": "cyan", "宽": 1.6, "头": 7}}
        箭["出现"] = {"起": i / 100, "止": (i + 1) / 100}
        vm["图元"].append(箭)
    exp = scene.get("expected", {})
    vm["面板"] = [
        {"标题": "Holonomy 读数", "行": [
            {"标签": "纬度", "值": f"{float(scene.get('latitude_deg', 45)):.1f}°"},
            {"标签": "球半径", "值": f"{R:.2f}"},
            {"标签": "曲面积分面积", "值": f"{float(exp.get('area', 0)):.4f}"},
            {"标签": "holonomy", "值": f"{float(exp.get('holonomy_deg', 0)):.2f}°"},
        ]},
    ]
    vm["说明"] = _说明(scene)
    return vm


# ---------------------------------------------------------------------------
# 近世代数：群作用对照（平面 D4 / 立体 A4）
# ---------------------------------------------------------------------------
def _mat2乘(A: list[list[float]], B: list[list[float]]) -> list[list[float]]:
    return [[A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
            [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]]]


def _mat2向量(A: list[list[float]], v: list[float]) -> list[float]:
    return [A[0][0] * v[0] + A[0][1] * v[1], A[1][0] * v[0] + A[1][1] * v[1]]


def _距2(a: list[float], b: list[float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _上标(k: int) -> str:
    table = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
    return str(k).translate(table)


def _去重2(点列: list[list[float]]) -> list[list[float]]:
    结果: list[list[float]] = []
    for p in 点列:
        if not any(_距2(p, q) < 1e-9 for q in 结果):
            结果.append(p)
    return 结果


def 平面二面体(n: int, p: list[float]) -> dict:
    theta = 2 * math.pi / n
    r = [[math.cos(theta), -math.sin(theta)], [math.sin(theta), math.cos(theta)]]
    s = [[1.0, 0.0], [0.0, -1.0]]
    元素 = []
    cur = [[1.0, 0.0], [0.0, 1.0]]
    for k in range(n):
        名称 = "e" if k == 0 else "r" + ("" if k == 1 else _上标(k))
        元素.append((名称, cur))
        cur = _mat2乘(cur, r)
    cur = [[1.0, 0.0], [0.0, 1.0]]
    for k in range(n):
        名称 = "s" if k == 0 else (("r" + ("" if k == 1 else _上标(k))) + "s")
        元素.append((名称, _mat2乘(cur, s)))
        cur = _mat2乘(cur, r)
    像 = [[float(x) for x in _mat2向量(M, p)] for _, M in 元素]
    轨道 = _去重2(像)
    稳定子 = sum(1 for q in 像 if _距2(q, p) < 1e-9)
    return {"阶": 2 * n, "元素": 元素, "像": 像, "轨道": 轨道, "稳定子": 稳定子}


def _单位(v: list[float]) -> list[float]:
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def _mat3乘(A: list[list[float]], B: list[list[float]]) -> list[list[float]]:
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mat3向量(A: list[list[float]], v: list[float]) -> list[float]:
    return [sum(A[i][k] * v[k] for k in range(3)) for i in range(3)]


def _距3(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def _罗德里格斯(axis: list[float], angle: float) -> list[list[float]]:
    x, y, z = _单位(axis)
    c, s = math.cos(angle), math.sin(angle)
    K = [[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]]
    K2 = _mat3乘(K, K)
    return [[(1.0 if i == j else 0.0) + s * K[i][j] + (1 - c) * K2[i][j] for j in range(3)] for i in range(3)]


def _同矩阵3(A: list[list[float]], B: list[list[float]]) -> bool:
    return max(abs(A[i][j] - B[i][j]) for i in range(3) for j in range(3)) < 1e-9


def _最近索引2(p: list[float], 点列: list[list[float]]) -> int:
    return min(range(len(点列)), key=lambda i: _距2(p, 点列[i]))


def _最近索引3(p: list[float], 点列: list[list[float]]) -> int:
    return min(range(len(点列)), key=lambda i: _距3(p, 点列[i]))


def _循环分解(perm: list[int]) -> tuple[list[list[int]], int]:
    seen = [False] * len(perm)
    cycles = []
    for i in range(len(perm)):
        if seen[i]:
            continue
        cur = []
        j = i
        while not seen[j]:
            seen[j] = True
            cur.append(j + 1)
            j = perm[j]
        cycles.append(cur)
    return cycles, len(cycles)


def _去重3(点列: list[list[float]]) -> list[list[float]]:
    结果: list[list[float]] = []
    for p in 点列:
        if not any(_距3(p, q) < 1e-9 for q in 结果):
            结果.append(p)
    return 结果


def 四面体旋转群(R: float) -> dict:
    k = R / math.sqrt(3)
    顶点 = [[k, k, k], [k, -k, -k], [-k, k, -k], [-k, -k, k]]
    面 = [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]]
    棱 = [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]
    候选 = [([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], "恒等")]
    for v in 顶点:
        轴 = _单位(v)
        标签 = "(" + ",".join(str(int(round(c / k))) for c in v) + ")"
        for 角, 文本 in ((2 * math.pi / 3, "120°"), (-2 * math.pi / 3, "-120°")):
            候选.append((_罗德里格斯(轴, 角), f"绕 {标签} 转 {文本}"))
    for 轴, 名 in (([1, 0, 0], "x"), ([0, 1, 0], "y"), ([0, 0, 1], "z")):
        候选.append((_罗德里格斯(轴, math.pi), f"绕 {名} 轴转 180°"))
    旋转 = []
    for M, 标签 in 候选:
        if not any(_同矩阵3(M, N) for N, _ in 旋转):
            旋转.append((M, 标签))
    像 = [[float(x) for x in _mat3向量(M, 顶点[0])] for M, _ in 旋转]
    顶点轨道 = _去重3(像)
    顶点稳定子 = sum(1 for q in 像 if _距3(q, 顶点[0]) < 1e-9)
    边中 = [(顶点[0][i] + 顶点[1][i]) / 2 for i in range(3)]
    边像 = [[float(x) for x in _mat3向量(M, 边中)] for M, _ in 旋转]
    棱轨道 = _去重3(边像)
    棱稳定子 = 0
    for M, _ in 旋转:
        a = _mat3向量(M, 顶点[0])
        b = _mat3向量(M, 顶点[1])
        if ((_距3(a, 顶点[0]) < 1e-9 and _距3(b, 顶点[1]) < 1e-9) or
                (_距3(a, 顶点[1]) < 1e-9 and _距3(b, 顶点[0]) < 1e-9)):
            棱稳定子 += 1
    return {"阶": len(旋转), "矩阵": 旋转, "顶点": 顶点, "面": 面, "棱": 棱,
            "像": 像, "顶点轨道": 顶点轨道, "顶点稳定子": 顶点稳定子,
            "棱轨道": 棱轨道, "棱稳定子": 棱稳定子}


def 适配_群作用对照(scene: dict) -> dict:
    plane = scene.get("plane", {})
    n = int(plane.get("n", 4))
    p = [float(plane.get("point", [1.5, 0.0])[0]), float(plane.get("point", [1.5, 0.0])[1])]
    solid = scene.get("solid", {})
    R = float(solid.get("circumradius", 1.6))
    P = 平面二面体(n, p)
    T = 四面体旋转群(R)
    左顶点 = [[1.5 * math.cos(2 * math.pi * i / n), 1.5 * math.sin(2 * math.pi * i / n)] for i in range(n)]
    右顶点 = T["顶点"]
    left_steps = []
    已见: list[list[float]] = []
    for i, ((名, M), q) in enumerate(zip(P["元素"], P["像"])):
        新 = not any(_距2(q, z) < 1e-9 for z in 已见)
        if 新:
            已见.append(q)
        置换 = [_最近索引2(_mat2向量(M, 左顶点[j]), 左顶点) for j in range(n)]
        循环, 循环数 = _循环分解(置换)
        left_steps.append({"序号": i + 1, "元素": 名, "像": q, "新像": 新,
                           "置换": 置换, "循环": 循环, "循环数": 循环数})
    right_steps = []
    已见3: list[list[float]] = []
    for i, ((M, 标签), q) in enumerate(zip(T["矩阵"], T["像"])):
        新 = not any(_距3(q, z) < 1e-9 for z in 已见3)
        if 新:
            已见3.append(q)
        置换 = [_最近索引3(_mat3向量(M, 右顶点[j]), 右顶点) for j in range(4)]
        循环, 循环数 = _循环分解(置换)
        right_steps.append({"序号": i + 1, "标签": 标签, "像": q, "新像": 新,
                            "置换": 置换, "循环": 循环, "循环数": 循环数})
    总步数 = len(left_steps) + len(right_steps)
    核对 = {
        "planeOrder": P["阶"], "planeOrbit": len(P["轨道"]), "planeStabilizer": P["稳定子"],
        "solidOrder": T["阶"], "solidVertexOrbit": len(T["顶点轨道"]),
        "solidVertexStabilizer": T["顶点稳定子"], "solidEdgeOrbit": len(T["棱轨道"]),
        "solidEdgeStabilizer": T["棱稳定子"],
    }
    return {
        "type": "dual_view",
        "title": scene.get("title", "近世代数 · 群作用对照"),
        "左": {
            "标题": f"平面：二面体群 D{n}",
            "阶": P["阶"],
            "canvas": {"宽": 480, "高": 480},
            "顶点": 左顶点,
            "顶点标签": [str(i + 1) for i in range(n)],
            "p": p,
            "步骤": left_steps,
            "轨道": P["轨道"],
            "稳定子": P["稳定子"],
            "等式": f"|G| = {P['阶']} = |轨道| {len(P['轨道'])} × |稳定子| {P['稳定子']}",
        },
        "右": {
            "标题": "立体：正四面体旋转群 ≅ A4",
            "canvas": {"宽": 480, "高": 480},
            "顶点": T["顶点"], "面": T["面"], "棱": T["棱"], "p": T["顶点"][0],
            "步骤": right_steps,
            "顶点轨道": T["顶点轨道"], "顶点稳定子": T["顶点稳定子"],
            "棱轨道": T["棱轨道"], "棱稳定子": T["棱稳定子"],
            "等式": (f"顶点 {T['阶']} = {len(T['顶点轨道'])} × {T['顶点稳定子']}　｜　"
                     f"棱 {T['阶']} = {len(T['棱轨道'])} × {T['棱稳定子']}"),
        },
        "过程": {"总步数": 总步数, "标签": "第 1 步", "末标签": f"第 {总步数} 步", "模式": "步进"},
        "核对": 核对,
    }


_分派 = {
    "topology_surface_3d": 适配_拓扑曲面,
    "differential_geometry_isometric_family": 适配_微分几何,
    "riemannian_holonomy": 适配_黎曼几何,
    "group_action_contrast": 适配_群作用对照,
}


def 适配三维场景(scene: dict) -> dict | None:
    fn = _分派.get(scene.get("type"))
    return fn(scene) if fn else None
