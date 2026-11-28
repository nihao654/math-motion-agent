"""技能：最优化一阶必要条件（FONC）的边界点几何演示。

这张图要回答的问题：
- 为什么 x₁ 不满足 FONC？——存在一个可行方向 d₁，使 ⟨∇f, d₁⟩ < 0。
- 为什么 x₂ 满足 FONC？——等高线与边界在 x₂ 相切，∇f 沿内法向，
  于是所有可行方向 d 都有 ⟨∇f, d⟩ ≥ 0。

技能把“椭圆可行域 + 目标函数 + 两个边界点”编译成受控 Scene JSON，
再用本地渲染器生成可拖拽、可扫描可行方向的 HTML。
"""
from __future__ import annotations

import math
import re
from typing import Any

import 最优化几何 as 几何
from 配置 import 主题映射, 默认主题
from 核验_最优化FONC import 核验 as 核验FONC
from 渲染_最优化FONC import render_fonc_html

技能信息 = {
    "编号": "最优化FONC",
    "名称": "最优化：FONC 边界点几何演示",
    "关键词": [
        "最优化", "优化", "FONC", "一阶必要条件", "一阶条件", "可行方向",
        "可行方向锥", "切锥", "梯度", "等高线", "水平集", "边界点",
        "局部极小", "局部最小", "约束优化", "KKT", "拉格朗日",
    ],
    "参数": {
        "θ1": "x₁ 的椭圆参数角（度），默认 130",
        "θ2": "x₂ 的椭圆参数角（度），默认 −25；α 自动取使等高线在此相切",
        "β": "目标函数二次项系数，默认 −0.1",
        "theme": "light | dark",
    },
    "核验项": [
        "边界点落在椭圆上", "梯度与数值差分一致", "x₁ 存在可行下降方向",
        "x₂ 梯度沿内法向", "x₂ 全可行锥内积非负", "切点处等高线与边界相切",
    ],
    "限制": "只演示单个光滑凸边界（椭圆）上的 FONC；不覆盖角点、多个约束、"
            "等式约束与二阶充分条件；动画是几何直觉，不代替完整证明。",
}

默认 = {
    "a": 2.6,
    "b": 1.9,
    "θ1_deg": 130.0,
    "θ2_deg": -25.0,
    "β": -0.1,
    "ψ1_deg": 72.0,
}


def 匹配(请求: str) -> float:
    text = 请求.lower()
    hits = sum(1 for k in 技能信息["关键词"] if k.lower() in text)
    strong = any(k in text for k in (
        "fonc", "一阶必要条件", "可行方向", "可行方向锥", "边界点",
        "局部极小", "约束优化", "最优化",
    ))
    if strong:
        return min(1.0, 0.78 + hits * 0.05)
    return min(0.62, hits * 0.16)


def 抽取参数(请求: str) -> dict[str, Any]:
    theme = 默认主题
    for word, value in 主题映射.items():
        if word in 请求:
            theme = value
            break

    def _取数(模式: str, 缺省: float) -> float:
        m = re.search(模式, 请求, re.I)
        return float(m.group(1)) if m else 缺省

    θ1 = _取数(r"(?:θ1|theta1|x1\s*角度|x₁\s*角度)\s*[=:：]?\s*(-?\d+(?:\.\d+)?)", 默认["θ1_deg"])
    θ2 = _取数(r"(?:θ2|theta2|x2\s*角度|x₂\s*角度)\s*[=:：]?\s*(-?\d+(?:\.\d+)?)", 默认["θ2_deg"])
    β = _取数(r"(?:β|beta)\s*[=:：]?\s*(-?\d+(?:\.\d+)?)", 默认["β"])

    # 避免 θ₂ 落在 ±90°（x=0，无法由相切条件反解 α）
    θ2 = max(-80.0, min(80.0, θ2))
    β = max(-2.0, min(-0.001, β))

    return {
        "a": 默认["a"],
        "b": 默认["b"],
        "θ1_deg": θ1,
        "θ2_deg": θ2,
        "β": β,
        "ψ1_deg": 默认["ψ1_deg"],
        "theme": theme,
    }


def 构建场景(参数: dict[str, Any]) -> dict[str, Any]:
    a = float(参数.get("a", 默认["a"]))
    b = float(参数.get("b", 默认["b"]))
    θ1 = math.radians(float(参数.get("θ1_deg", 默认["θ1_deg"])))
    θ2 = math.radians(float(参数.get("θ2_deg", 默认["θ2_deg"])))
    β = float(参数.get("β", 默认["β"]))
    ψ1 = math.radians(float(参数.get("ψ1_deg", 默认["ψ1_deg"])))
    α = 几何.计算_α_使相切(a, b, θ2, β)

    x1 = 几何.点分析(a, b, α, β, θ1, ψ1)
    x2 = 几何.点分析(a, b, α, β, θ2, 0.0)
    x1.update({"name": "x1", "label": "x₁"})
    x2.update({"name": "x2", "label": "x₂"})

    checks = [
        {
            "name": "边界点落在椭圆上",
            "expression": "x²/a² + y²/b² = 1",
            "value": f"{max(x1['boundary_error'], x2['boundary_error']):.1e}",
            "status": "已核验" if max(x1["boundary_error"], x2["boundary_error"]) < 1e-12 else "失败",
            "note": "两个待判点都由椭圆参数方程生成，误差在机器精度内。",
        },
        {
            "name": "x₁ 的可行下降方向",
            "expression": "⟨∇f(x₁), d₁⟩ < 0",
            "value": f"{x1['dot_d']:.4f}",
            "status": "已核验" if x1["d_feasible"] and x1["dot_d"] < -1e-3 else "失败",
            "note": "d₁ 落在切锥内部（n·d₁ < 0），沿它走一小步仍在 Ω 内，且 f 下降。",
        },
        {
            "name": "x₂ 的切向分量",
            "expression": "⟨∇f(x₂), t⟩ = 0",
            "value": f"{x2['g_tangent']:.1e}",
            "status": "已核验" if abs(x2["g_tangent"]) < 1e-7 else "失败",
            "note": "∇f(x₂) 与内法向平行；等高线在 x₂ 与边界相切。",
        },
        {
            "name": "x₂ 全可行锥非负",
            "expression": "min_{d∈T} ⟨∇f(x₂), d⟩ ≥ 0",
            "value": f"{x2['min_dot']:.1e}",
            "status": "已核验" if x2["min_dot"] > -1e-7 else "失败",
            "note": "扫描整个半平面切锥（含切向端点），内积最小值为 0。",
        },
        {
            "name": "FONC 判定",
            "expression": "x₁ 不满足，x₂ 满足",
            "value": f"x₁={x1['fonc']}，x₂={x2['fonc']}",
            "status": "已核验" if (not x1["fonc"] and x2["fonc"]) else "失败",
            "note": "FONC 是局部极小点的必要条件；x₂ 满足只说明“可能是”。",
        },
    ]

    steps = [
        {
            "title": "等高线与可行域边界",
            "body": "Ω 是椭圆可行域。三条虚线是 f=1,2,3 的等高线；"
                    "青色是过 x₁ 的等高线，它横穿边界；金色是过 x₂ 的等高线，它与边界相切。",
        },
        {
            "title": "在待判点画梯度",
            "body": "红色箭头 ∇f 垂直于过该点的等高线，并指向 f 增大的一侧。"
                    "这里越往左上 f 越大。",
        },
        {
            "title": "画可行方向锥",
            "body": "绿色半圆是边界点处的切锥：所有朝内的可行方向。"
                    "d₁ 落在锥内，是严格可行方向。",
        },
        {
            "title": "比较梯度与整个锥",
            "body": "x₁ 的 d₁ 与 ∇f 成钝角（内积<0）⇒ 不满足 FONC，必非局部极小点；"
                    "x₂ 的 ∇f 沿内法向，所有可行方向内积≥0 ⇒ 满足 FONC（仅说明“可能是”）。",
        },
    ]

    return {
        "schema_version": "1.0",
        "type": "optimization_fonc_geometry",
        "title": "6.3 几何演示：满足与不满足 FONC 的两种边界点",
        "subtitle": "约束最优解常出现在边界上，此时 ∇f ≠ 0。"
                    "判断 FONC 只需看：梯度与整个可行方向锥的夹角。",
        "theme": 参数.get("theme", 默认主题),
        "region": {
            "a": a, "b": b, "center": [0.0, 0.0], "label": "Ω",
            "formula": "Ω = {(x, y) : x²/a² + y²/b² ≤ 1}",
        },
        "objective": {
            "alpha": α,
            "beta": β,
            "formula": "f(x, y) = −x + αy + (β/2)y²",
            "gradient_formula": "∇f = (−1, α + βy)",
            "alpha_from_tangency": True,
        },
        "contours": [1.0, 2.0, 3.0],
        "points": [x1, x2],
        "expected": {
            "x1": {"fonc": x1["fonc"], "min_dot": x1["min_dot"], "dot_d1": x1["dot_d"]},
            "x2": {"fonc": x2["fonc"], "min_dot": x2["min_dot"],
                   "tangency_cross": x2["tangency_cross"]},
        },
        "checks": checks,
        "steps": steps,
        "insight": "x₂ 的 ∇f 并不是“随便朝内”，而是恰好沿内法向——"
                   "这等价于过 x₂ 的等高线与边界相切。把 x₂ 拖离切点，"
                   "红色下降方向立刻出现，FONC 就失效了。",
        "notes": "场景由技能编译，数值由独立核验器复算；"
                 "拖拽与扫描只改变几何参数，不改变数学判定规则。",
        "输出名": "index.html",
        "场景名": "场景.json",
    }


def 核验(场景: dict[str, Any]):
    return 核验FONC(场景)


def 渲染(场景: dict[str, Any], 档位: str = "简略") -> str:
    return render_fonc_html(场景)


def 修复(请求: str, 参数: dict[str, Any], 错误: list[str]) -> dict[str, Any]:
    新参数 = dict(参数)
    新参数.update({
        "a": 默认["a"], "b": 默认["b"],
        "θ1_deg": 默认["θ1_deg"], "θ2_deg": 默认["θ2_deg"],
        "β": 默认["β"], "ψ1_deg": 默认["ψ1_deg"],
        "警告": "FONC 演示参数无效，已回退到教材默认位置：" + "；".join(错误[:3]),
    })
    return 新参数
