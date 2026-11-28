"""技能：最速下降法在等高线上的锯齿路径。

二次目标 f(x,y)=1/2(λ₁x²+λ₂y²)：
- 等高线是同心椭圆；
- 每一步沿 -∇f(x_k)；
- 精确线搜索取 α_k = (g_k·g_k)/(g_k·A g_k)；
- 对二次函数，g_{k+1}·g_k = 0，所以相邻两段路径垂直。

页面把这套几何画成可播放、可调条件数和起点的动态图。
"""
from __future__ import annotations

import math
import re
from typing import Any

import 最速下降几何 as 几何
from 配置 import 主题映射, 默认主题
from 核验_最速下降 import 核验 as 核验下降
from 渲染_最速下降 import render_descent_html

技能信息 = {
    "编号": "最速下降",
    "名称": "最速下降法：等高线上的锯齿路径",
    "关键词": [
        "最速下降", "梯度下降", "负梯度", "精确线搜索", "线搜索", "锯齿",
        "正交", "等高线", "等值线", "抛物曲面", "条件数", "步长",
        "steepest descent", "gradient descent", "zigzag",
    ],
    "参数": {
        "κ": "条件数 λ₂/λ₁，默认 3，范围 [1.2, 10]",
        "x0": "起点 (x₀,y₀)，默认 (2.2,1.4)",
        "steps": "下降步数，默认 2",
        "theme": "light | dark",
    },
    "核验项": [
        "精确线搜索步长", "相邻梯度正交", "函数值严格下降",
        "落点在新等值线上", "数值线搜索极小", "路径收敛",
    ],
    "限制": "演示二次目标 + 精确线搜索；固定步长、非二次函数与高维情形未覆盖。",
}

默认κ = 3.0
默认起点 = (1.8, 1.2)
默认步数 = 2


def 匹配(请求: str) -> float:
    text = 请求.lower()
    hits = sum(1 for k in 技能信息["关键词"] if k.lower() in text)
    strong = any(k in text for k in (
        "最速下降", "梯度下降", "负梯度", "精确线搜索", "锯齿", "锯齿路径",
        "相邻两段垂直", "steepest descent", "gradient descent",
    ))
    if strong:
        return min(1.0, 0.82 + hits * 0.04)
    return min(0.62, hits * 0.16)


def 抽取参数(请求: str) -> dict[str, Any]:
    theme = 默认主题
    for word, value in 主题映射.items():
        if word in 请求:
            theme = value
            break

    κ = 默认κ
    m = re.search(r"(?:κ|kappa|条件数)\s*[=:：]?\s*(\d+(?:\.\d+)?)", 请求, re.I)
    if m:
        κ = float(m.group(1))
    κ = max(1.2, min(10.0, κ))

    steps = 默认步数
    m = re.search(r"(?:步数|steps?)\s*[=:：]?\s*(\d+)", 请求, re.I)
    if m:
        steps = int(m.group(1))
    steps = max(1, min(8, steps))

    x0, y0 = 默认起点
    m = re.search(r"x0\s*[=:：]\s*\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)", 请求, re.I)
    if m:
        x0, y0 = float(m.group(1)), float(m.group(2))
    x0 = max(-3.0, min(3.0, x0))
    y0 = max(-2.0, min(2.0, y0))

    return {"κ": κ, "x0": x0, "y0": y0, "steps": steps, "theme": theme}


def 构建场景(参数: dict[str, Any]) -> dict[str, Any]:
    λ1 = 几何.默认λ1
    λ2 = float(参数.get("κ", 默认κ))
    start = (float(参数.get("x0", 默认起点[0])), float(参数.get("y0", 默认起点[1])))
    steps = int(参数.get("steps", 默认步数))
    v = 几何.验证(λ1, λ2, start, steps)
    序列 = v["sequence"]
    起点 = 序列[0]
    终点 = 序列[-1]

    checks = [
        {
            "name": "精确线搜索步长",
            "expression": "α_k = (g_k·g_k)/(g_k·A g_k)",
            "value": f"{max((it.get('alpha', 0) for it in 序列)):.4f}（最大）",
            "status": "已核验" if v["max_recurrence_error"] < 1e-12 else "失败",
            "note": "每步递推 x_{k+1}=x_k−α_k g_k 的复算误差。",
        },
        {
            "name": "相邻梯度正交",
            "expression": "g_{k+1}·g_k/(‖g_{k+1}‖‖g_k‖) = 0",
            "value": f"{v['max_orthogonality']:.1e}",
            "status": "已核验" if v["max_orthogonality"] < 1e-12 else "失败",
            "note": "精确线搜索的驻点条件，数值上等于机器精度。",
        },
        {
            "name": "函数值严格下降",
            "expression": "f(x_{k+1}) < f(x_k)",
            "value": f"最小下降 {v['min_decrease']:.1e}",
            "status": "已核验" if v["min_decrease"] > 0 else "失败",
            "note": "每次精确线搜索都取到该方向上的最小值。",
        },
        {
            "name": "落点在新等值线上",
            "expression": "g_k·(x_k−x_{k-1}) = 0",
            "value": f"{v['max_tangency_error']:.1e}",
            "status": "已核验" if v["max_tangency_error"] < 1e-10 else "失败",
            "note": "上一条线段在 x_k 处与 C_k 相切；下一条线段沿 C_k 的法向。",
        },
        {
            "name": "数值线搜索极小",
            "expression": "f(x_k−αg_k) ≥ f(x_{k+1})",
            "value": f"{v['max_line_search_error']:.1e}",
            "status": "已核验" if v["max_line_search_error"] < 1e-12 else "失败",
            "note": "在 α_k 左右各扰动，函数值都不小于 x_{k+1}。",
        },
        {
            "name": "路径向中心收缩",
            "expression": "‖x_N‖ < ‖x_0‖",
            "value": f"{v['final_norm']:.3f}",
            "status": "已核验" if v["final_norm"] < math.hypot(*start) else "失败",
            "note": f"条件数 κ={v['condition_number']:.2f}；步数 {steps}；"
                    "步数越多越接近中心 x*=0。",
        },
    ]

    steps_text = [
        {
            "title": "画等高线与起点",
            "body": "二次目标 f(x,y)=1/2(λ₁x²+λ₂y²) 的等高线是同心椭圆；x⁰ 在 C₀ 上。",
        },
        {
            "title": "沿负梯度走到下一条等高线",
            "body": "从 x⁰ 沿 −∇f(x⁰) 走；精确线搜索停在该方向的最小点 x¹，"
                    "它落在更小的等值线 C₁ 上。",
        },
        {
            "title": "在拐点看正交",
            "body": "上一段在 x¹ 处与 C₁ 相切；下一段沿 −∇f(x¹)，是 C₁ 的法向。"
                    "切向 ⊥ 法向，所以两段成 90°。",
        },
        {
            "title": "重复得到锯齿",
            "body": "每一段都“法向出发、切向到达”，折线在相邻等高线之间来回穿，"
                    "形成锯齿；条件数越大，锯齿越尖。",
        },
    ]

    return {
        "schema_version": "1.0",
        "type": "steepest_descent_path",
        "title": "最速下降法：等高线上的锯齿路径",
        "subtitle": "每一步沿负梯度，精确线搜索落到下一条等高线；"
                    "相邻两段严格垂直——这就是锯齿的几何来源。",
        "theme": 参数.get("theme", 默认主题),
        "problem": {
            "kind": "quadratic_diagonal",
            "lambda1": λ1,
            "lambda2": λ2,
            "matrix": [[λ1, 0.0], [0.0, λ2]],
            "formula": "f(x, y) = 1/2 (λ₁x² + λ₂y²)，"
                       "∇f = (λ₁x, λ₂y)，A = diag(λ₁, λ₂)",
            "condition_number": λ2 / λ1 if λ2 >= λ1 else λ1 / λ2,
        },
        "start": [start[0], start[1]],
        "steps": steps,
        "iterates": 序列,
        "expected": {
            "max_orthogonality": v["max_orthogonality"],
            "min_decrease": v["min_decrease"],
            "max_recurrence_error": v["max_recurrence_error"],
            "max_level_error": v["max_level_error"],
            "max_tangency_error": v["max_tangency_error"],
            "max_line_search_error": v["max_line_search_error"],
            "final_norm": v["final_norm"],
            "condition_number": v["condition_number"],
        },
        "checks": checks,
        "steps_text": steps_text,
        "insight": "正交性不是巧合：精确线搜索让方向导数在 x_{k+1} 处为零，"
                   "即 g_{k+1}·g_k=0；下一段又是新等高线的法向，所以路径只能锯齿式前进。",
        "notes": "场景由最速下降几何内核编译；独立核验器重新计算每一步、正交性和数值线搜索。",
        "输出名": "最速下降.html",
        "场景名": "最速下降场景.json",
    }


def 核验(场景: dict[str, Any]):
    return 核验下降(场景)


def 渲染(场景: dict[str, Any], 档位: str = "简略") -> str:
    return render_descent_html(场景, 档位=档位)


def 修复(请求: str, 参数: dict[str, Any], 错误: list[str]) -> dict[str, Any]:
    return {
        "κ": 默认κ,
        "x0": 默认起点[0],
        "y0": 默认起点[1],
        "steps": 默认步数,
        "theme": 参数.get("theme", 默认主题),
        "警告": "最速下降参数无效，已回退到 κ=3、x⁰=(1.8,1.2)、2 步：" + "；".join(错误[:3]),
    }
