"""技能：球面上的平行移动与 holonomy。"""
from __future__ import annotations

import math
import re
from typing import Any

from 配置 import 主题映射, 默认主题
from 核验_黎曼几何 import 核验 as 核验黎曼
from 渲染_黎曼几何 import render_holonomy_html

技能信息 = {
    "编号": "黎曼几何",
    "名称": "黎曼几何：平行移动与 Holonomy",
    "关键词": ["黎曼几何", "平行移动", "holonomy", "和乐", "高斯曲率",
             "gauss-bonnet", "曲率", "球面几何", "联络", "测地线",
             "微分几何", "3d 几何"],
    "参数": {
        "latitude_deg": "纬线极角 θ，5–90°",
        "radius": "球面半径，默认 1",
        "theme": "dark | light",
    },
    "核验项": ["单位切向量", "平行移动角度", "Gauss–Bonnet K·A", "半径无关性"],
    "限制": "只演示球面上的纬线平行移动；一般曲面/一般联络尚未覆盖；动画是几何直觉，不代替完整证明。",
}

默认纬度 = 45
默认半径 = 1.0


def 匹配(请求: str) -> float:
    text = 请求.lower()
    hits = sum(1 for k in 技能信息["关键词"] if k.lower() in text)
    strong = any(k in text for k in ("黎曼", "平行移动", "holonomy", "和乐", "gauss-bonnet", "高斯曲率"))
    if strong:
        return min(1.0, 0.75 + hits * 0.08)
    return min(0.6, hits * 0.15)


def 抽取参数(请求: str) -> dict[str, Any]:
    theme = 默认主题
    for word, value in 主题映射.items():
        if word in 请求:
            theme = value
            break

    lat = 默认纬度
    m = re.search(r"(?:纬度|极角|theta|θ)\s*[=:：]?\s*(\d+(?:\.\d+)?)", 请求, re.I)
    if m:
        lat = float(m.group(1))
    lat = max(5.0, min(90.0, lat))
    return {"latitude_deg": lat, "radius": 默认半径, "theme": theme}


def 构建场景(参数: dict[str, Any]) -> dict[str, Any]:
    lat = float(参数.get("latitude_deg", 默认纬度))
    radius = float(参数.get("radius", 默认半径))
    theta = math.radians(lat)
    area = 2 * math.pi * radius * radius * (1 - math.cos(theta))
    K = 1.0 / (radius * radius)
    hol = 2 * math.pi * (1 - math.cos(theta))
    return {
        "schema_version": "1.0",
        "type": "riemannian_holonomy",
        "title": "黎曼几何：平行移动与 Holonomy",
        "subtitle": "球面上沿纬线平行移动切向量；绕一圈后，向量旋转角等于曲率积分 "
                    "∫ K dA = 2π(1−cosθ)。",
        "autoplay": True,
        "latitude_deg": lat,
        "radius": radius,
        "theme": 参数.get("theme", 默认主题),
        "expected": {
            "area": area,
            "curvature": K,
            "holonomy_rad": hol,
            "holonomy_deg": math.degrees(hol),
        },
        "steps": [
            {"title": "取切向量", "body": "在纬线上一点取单位切向量 v(0)。"},
            {"title": "平行移动", "body": "沿纬线移动，v 保持长度与切向，但相对局部标架旋转。"},
            {"title": "绕一圈", "body": "回到起点，v 相对 v(0) 旋转 2π(1−cosθ)。"},
            {"title": "Gauss–Bonnet", "body": "旋转角 = ∫K dA；球面 K=1/R²，球冠面积 2πR²(1−cosθ)。"},
        ],
        "notes": "动画展示平行移动的几何直觉；角度由解析公式与数值积分独立核验。",
    }


def 核验(场景: dict[str, Any]):
    return 核验黎曼(场景)


def 渲染(场景: dict[str, Any], 档位: str = "简略") -> str:
    return render_holonomy_html(场景)


def 修复(请求: str, 参数: dict[str, Any], 错误: list[str]) -> dict[str, Any]:
    return {
        "latitude_deg": 默认纬度,
        "radius": 默认半径,
        "theme": 参数.get("theme", 默认主题),
        "警告": "黎曼几何参数无效，已回退到 θ=45°：" + "；".join(错误[:3]),
    }
