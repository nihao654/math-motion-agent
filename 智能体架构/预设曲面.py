"""预设参数曲面表。

扩展一个新曲面 = 在 预设曲面 表里加一条 + 写一个求值函数；
不允许模型或用户传入自由文本表达式。
"""
from __future__ import annotations

import math
from typing import Any, Callable

PI = math.pi


def _环面(u: float, v: float, p: dict[str, float]) -> list[float]:
    R, r = p.get("R", 2.0), p.get("r", 0.7)
    return [(R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v)]


def _莫比乌斯带(u: float, v: float, p: dict[str, float]) -> list[float]:
    R, w = p.get("R", 2.0), p.get("w", 0.7)
    k = R + w * v * math.cos(u / 2)
    return [k * math.cos(u), k * math.sin(u), w * v * math.sin(u / 2)]


def _克莱因瓶(u: float, v: float, p: dict[str, float]) -> list[float]:
    R = p.get("R", 2.0)
    k = R + math.cos(u / 2) * math.sin(v) - math.sin(u / 2) * math.sin(2 * v)
    return [k * math.cos(u), k * math.sin(u), math.sin(u / 2) * math.sin(v) + math.cos(u / 2) * math.sin(2 * v)]


def _球面(u: float, v: float, p: dict[str, float]) -> list[float]:
    R = p.get("radius", p.get("R", 1.0))
    return [R * math.sin(v) * math.cos(u), R * math.sin(v) * math.sin(u), R * math.cos(v)]


def _双曲抛物面(u: float, v: float, p: dict[str, float]) -> list[float]:
    s = p.get("scale", 1.0)
    return [s * u, s * v, s * (u * u - v * v)]


def _螺旋悬链族(u: float, v: float, p: dict[str, float]) -> list[float]:
    t = p.get("t", 0.0)
    tt = t * PI / 2
    ct, st = math.cos(tt), math.sin(tt)
    sh, ch = math.sinh(v), math.cosh(v)
    return [
        ct * sh * math.sin(u) + st * ch * math.cos(u),
        -ct * sh * math.cos(u) + st * ch * math.sin(u),
        u * ct + v * st,
    ]


预设曲面: dict[str, dict[str, Any]] = {
    "环面": {
        "u": [0, 2 * PI], "v": [0, 2 * PI], "默认参数": {"R": 2.0, "r": 0.7},
        "u段": 72, "v段": 32, "求值": _环面,
        "说明": "甜甜圈表面；R 为中心半径，r 为管半径。",
    },
    "莫比乌斯带": {
        "u": [0, 2 * PI], "v": [-0.5, 0.5], "默认参数": {"R": 2.0, "w": 0.8},
        "u段": 96, "v段": 16, "求值": _莫比乌斯带,
        "说明": "把纸带扭转 180° 后首尾相接；只有一个面、一条边。",
    },
    "克莱因瓶": {
        "u": [0, 2 * PI], "v": [0, 2 * PI], "默认参数": {"R": 2.0},
        "u段": 72, "v段": 32, "求值": _克莱因瓶,
        "说明": "figure-8 浸入；三维中必然自交。",
    },
    "球面": {
        "u": [0, 2 * PI], "v": [0, PI], "默认参数": {"radius": 1.0},
        "u段": 48, "v段": 28, "求值": _球面,
        "说明": "半径为 radius 的球面。",
    },
    "双曲抛物面": {
        "u": [-1, 1], "v": [-1, 1], "默认参数": {"scale": 1.0},
        "u段": 48, "v段": 48, "求值": _双曲抛物面,
        "说明": "z = scale·(u² − v²) 的马鞍面。",
    },
    "螺旋面-悬链面族": {
        "u": [-PI, PI], "v": [-1.2, 1.2], "默认参数": {"t": 0.0},
        "u段": 96, "v段": 24, "求值": _螺旋悬链族,
        "说明": "Bonnet 等距族：t=0 为螺旋面，t=1 为悬链面。",
    },
}


def 求值(名称: str, u: float, v: float, 参数: dict[str, float] | None = None) -> list[float]:
    """按预设名称求一个点；未知名称直接报错。"""
    if 名称 not in 预设曲面:
        raise KeyError(f"未知预设曲面：{名称}。可用：" + "、".join(预设曲面))
    spec = 预设曲面[名称]
    合并 = dict(spec["默认参数"])
    合并.update(参数 or {})
    fn: Callable[[float, float, dict[str, float]], list[float]] = spec["求值"]
    return fn(u, v, 合并)


def 生成网格(名称: str, 参数: dict[str, float] | None = None,
            u段: int | None = None, v段: int | None = None) -> dict[str, Any]:
    """把预设曲面采样成三角网格：{"顶点": [[x,y,z],...], "索引": [[i,j,k],...]}。"""
    if 名称 not in 预设曲面:
        raise KeyError(f"未知预设曲面：{名称}。可用：" + "、".join(预设曲面))
    spec = 预设曲面[名称]
    u0, u1 = spec["u"]
    v0, v1 = spec["v"]
    nu = max(2, int(u段 or spec["u段"]))
    nv = max(2, int(v段 or spec["v段"]))
    合并 = dict(spec["默认参数"])
    合并.update(参数 or {})
    fn = spec["求值"]
    顶点: list[list[float]] = []
    for j in range(nv + 1):
        v = v0 + (v1 - v0) * j / nv
        for i in range(nu + 1):
            u = u0 + (u1 - u0) * i / nu
            顶点.append([float(x) for x in fn(u, v, 合并)])
    索引: list[list[int]] = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            b = a + 1
            c = a + (nu + 1)
            d = c + 1
            索引.append([a, b, d])
            索引.append([a, d, c])
    return {"顶点": 顶点, "索引": 索引, "参数": 合并, "名称": 名称}


def 曲面名称(kind: str) -> str:
    """场景里的 kind → 预设曲面名称。"""
    映射 = {
        "mobius": "莫比乌斯带",
        "torus": "环面",
        "sphere": "球面",
        "klein": "克莱因瓶",
        "hyperbolic_paraboloid": "双曲抛物面",
        "helicoid_catenoid": "螺旋面-悬链面族",
    }
    if kind not in 映射:
        raise KeyError(f"未注册的曲面 kind：{kind}")
    return 映射[kind]
