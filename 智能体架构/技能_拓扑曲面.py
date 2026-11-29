"""技能：3D 拓扑曲面（Klein 瓶 / Möbius 带 / 环面 / 球面）。"""
from __future__ import annotations

from typing import Any

from 配置 import 主题映射, 默认主题
from 核验_拓扑曲面 import 核验 as 核验拓扑
from 渲染_拓扑曲面 import render_topology_html

技能信息 = {
    "编号": "拓扑曲面",
    "名称": "3D 拓扑曲面：Klein 瓶 / Möbius 带 / 环面 / 球面",
    "关键词": ["拓扑", "klein", "克莱因", "克莱因瓶", "mobius", "möbius", "莫比乌斯",
             "环面", "甜甜圈", "球面", "双面", "单面", "只有一个面", "不可定向",
             "欧拉示性数", "可定向", "亏格", "χ"],
    "参数": {
        "surface": "klein | mobius | torus | sphere",
        "theme": "dark | light",
    },
    "核验项": ["χ", "可定向性", "边界分量", "Klein 闭合回路法向量翻转", "Möbius 法向量翻转"],
    "限制": "四个标准曲面的教学示意；Klein 瓶用 figure-8 浸入，3D 中必然自交；"
            "动画用于建立单面性直觉，不替代拓扑学证明。",
}

曲面数据 = {
    "klein": {
        "kind": "klein", "label": "Klein 瓶",
        "R": 2.2, "uSegments": 112, "vSegments": 48,
        "color": "#c400ff",
        "lightColor": "#c3cbd8",
        "facts": {"chi": "0", "orientable": "否", "boundary": "0", "genus": "—（非定向）"},
        "caption": "Klein 瓶：闭曲面，χ=0，不可定向；沿闭合回路走一圈，法向量会反向——它只有一个面。",
        "description": "3D 里的 Klein 瓶必然自交；这是 figure-8 浸入。点“沿回路走一圈”，"
                       "看红色法向量回到起点后指向相反方向。",
    },
    "mobius": {
        "kind": "mobius", "label": "Möbius 带",
        "R": 2.3, "w": 0.82, "uSegments": 96, "vSegments": 12,
        "color": "#59e3ff",
        "lightColor": "#9fd3e3",
        "facts": {"chi": "0", "orientable": "否", "boundary": "1", "genus": "—（非定向）"},
        "caption": "Möbius 带：沿着中线走一圈，法向量会反向；它只有一个面、一条边。",
        "description": "把一条纸带扭转 180° 后首尾相接。点“沿中线走一圈”看法向量翻转。",
    },
    "torus": {
        "kind": "torus", "label": "环面",
        "R": 2.05, "r": 0.72, "uSegments": 72, "vSegments": 28,
        "color": "#8fc7ff",
        "lightColor": "#aebdd8",
        "facts": {"chi": "0", "orientable": "是", "boundary": "0", "genus": "1"},
        "caption": "环面：可定向，χ=0；经线和纬线是两条不同的非收缩闭曲线。",
        "description": "甜甜圈表面。它有一个洞，亏格 1；青蓝/青绿曲线是经线和纬线。",
    },
    "sphere": {
        "kind": "sphere", "label": "球面",
        "radius": 2.05, "uSegments": 40, "vSegments": 32,
        "color": "#49e0c2",
        "lightColor": "#b7e1d6",
        "facts": {"chi": "2", "orientable": "是", "boundary": "0", "genus": "0"},
        "caption": "球面：可定向，χ=2；任何闭曲线都能收缩成一点。",
        "description": "没有洞的闭曲面。与环面相比，球面的欧拉示性数是 2。",
    },
}


def 匹配(请求: str) -> float:
    text = 请求.lower()
    hits = sum(1 for k in 技能信息["关键词"] if k.lower() in text)
    return min(1.0, hits / 2) if hits else 0.0


def 抽取参数(请求: str) -> dict[str, Any]:
    text = 请求.lower()
    if "klein" in text or "克莱因" in text:
        surface = "klein"
    elif "mobius" in text or "莫比乌斯" in text:
        surface = "mobius"
    elif "环面" in text or "甜甜圈" in text:
        surface = "torus"
    elif "球面" in text:
        surface = "sphere"
    else:
        surface = "mobius"

    theme = 默认主题
    for word, value in 主题映射.items():
        if word in 请求:
            theme = value
            break
    return {"surface": surface, "theme": theme}


def 构建场景(参数: dict[str, Any]) -> dict[str, Any]:
    surface = 参数.get("surface", "mobius")
    if surface not in 曲面数据:
        surface = "mobius"
    result = {
        "schema_version": "1.0",
        "type": "topology_surface_3d",
        "title": "拓扑实验室：Klein 瓶、Möbius 带、环面与球面",
        "subtitle": "拖动旋转、滚轮缩放；点“沿回路走一圈”观察 Klein 瓶的法向量如何反向。"
                    " 曲面由参数方程在本地生成，帧不经过模型。",
        "default": surface,
        "surfaces": 曲面数据,
        "theme": 参数.get("theme", 默认主题),
        "euler_formula": "χ = V − E + F",
        "notes": "网格只用于可视化；χ、可定向性、边界数都是拓扑不变量。"
                 "动画用于建立直觉，不代替拓扑学证明。",
    }
    if surface == "klein":
        result["输出名"] = "克莱因瓶演示.html"
        result["场景名"] = "克莱因瓶场景.json"
    return result


def 核验(场景: dict[str, Any]):
    return 核验拓扑(场景)


def 渲染(场景: dict[str, Any], 档位: str = "简略") -> str:
    return render_topology_html(场景)


def 修复(请求: str, 参数: dict[str, Any], 错误: list[str]) -> dict[str, Any]:
    return {"surface": "mobius", "theme": 默认主题,
            "警告": "拓扑参数无效，已回退到 Möbius 带：" + "；".join(错误[:3])}
