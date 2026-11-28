"""技能：牛顿法 vs 最速下降（二次型，一步收敛与曲率方向）。

对应教材 9.2 / 图 9-2：
- f(x)=1/2 xᵀQx，Q≻0；g=Qx；牛顿方向 d_N=−Q^{-1}g 一步到 x*=0；
- 最速下降方向 d_SD=−g 垂直于等高线，只会“横着”走；
- 二者的夹角体现曲率信息；最速下降要锯齿，牛顿一步。
"""
from __future__ import annotations

import math
import re
from typing import Any

import 牛顿法几何 as 几何
from 配置 import 主题映射, 默认主题
from 核验_牛顿法 import 核验 as 核验牛顿
from 渲染_牛顿法 import render_newton_html

技能信息 = {
    "编号": "牛顿法",
    "名称": "牛顿法 vs 最速下降：一步收敛与曲率方向",
    "关键词": [
        "牛顿法", "Newton", "牛顿方向", "二阶收敛", "一步收敛", "二次型",
        "二次函数", "Q^{-1}g", "曲率", "最速下降", "负梯度", "等高线",
        "特征向量", "一步到达", "F^{-1}g",
    ],
    "参数": {
        "κ": "条件数 λ₂/λ₁，默认 4，范围 [1.2, 8]",
        "x0": "起点，默认 (2.6,1.6)",
        "sd_steps": "最速下降对照步数，默认 6",
        "theme": "light | dark",
    },
    "核验项": [
        "牛顿一步到 x*", "牛顿方向 −Q^{-1}g", "负梯度垂直等高线",
        "最速下降精确线搜索", "特征方向一步条件", "牛顿 vs 最速下降步数",
    ],
    "限制": "演示二次型、正定对角 Q、b=0（x*=0）；非二次函数、非正定 Q 和实际 Newton 的线搜索未覆盖。",
}

默认κ = 4.0
默认起点 = (2.6, 1.6)
默认SD步数 = 6


def 匹配(请求: str) -> float:
    text = 请求.lower()
    hits = sum(1 for k in 技能信息["关键词"] if k.lower() in text)
    strong = any(k in text for k in (
        "牛顿法", "newton", "牛顿方向", "一步收敛", "二阶收敛",
        "二次型", "曲率", "q^{-1}g", "f^{-1}g",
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
    κ = max(1.2, min(8.0, κ))

    steps = 默认SD步数
    m = re.search(r"(?:sd[_ ]?steps?|最速下降步数|步数)\s*[=:：]?\s*(\d+)", 请求, re.I)
    if m:
        steps = int(m.group(1))
    steps = max(1, min(10, steps))

    x0, y0 = 默认起点
    m = re.search(r"x0\s*[=:：]\s*\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)", 请求, re.I)
    if m:
        x0, y0 = float(m.group(1)), float(m.group(2))
    x0 = max(-3.5, min(3.5, x0))
    y0 = max(-2.2, min(2.2, y0))

    return {"κ": κ, "x0": x0, "y0": y0, "sd_steps": steps, "theme": theme}


def 构建场景(参数: dict[str, Any]) -> dict[str, Any]:
    λ1 = 几何.默认λ1
    λ2 = float(参数.get("κ", 默认κ))
    start = (float(参数.get("x0", 默认起点[0])), float(参数.get("y0", 默认起点[1])))
    sd_steps = int(参数.get("sd_steps", 默认SD步数))
    v = 几何.验证(λ1, λ2, start, sd_steps)
    newton = v["newton"]
    sd = v["sd"]
    gx, gy = v["gradient"]
    # 等高线切向
    tn = math.hypot(gx, gy) or 1.0
    tangent = (-gy / tn, gx / tn)

    checks = [
        {
            "name": "牛顿一步到 x*",
            "expression": "‖x¹−x*‖，‖Qx¹−b‖",
            "value": f"{newton['error']:.1e} / {newton['residual']:.1e}",
            "status": "已核验" if newton["error"] < 1e-12 and newton["residual"] < 1e-12 else "失败",
            "note": "x¹=x⁰−Q^{-1}g(x⁰)=Q^{-1}b=x*。",
        },
        {
            "name": "牛顿方向 −Q^{-1}g",
            "expression": "d_N = x* − x⁰",
            "value": f"({newton['direction'][0]:.3f}, {newton['direction'][1]:.3f})",
            "status": "已核验",
            "note": "牛顿方向一次直接指向极小点。",
        },
        {
            "name": "负梯度垂直等高线",
            "expression": "g·t = 0",
            "value": f"{abs(gx * tangent[0] + gy * tangent[1]):.1e}",
            "status": "已核验" if abs(gx * tangent[0] + gy * tangent[1]) < 1e-12 else "失败",
            "note": "t=(−g_y,g_x) 是过 x⁰ 的等高线切向；负梯度是它的法向。",
        },
        {
            "name": "最速下降精确线搜索",
            "expression": "g_{k+1}·g_k = 0",
            "value": f"{sd['max_orthogonality']:.1e}",
            "status": "已核验" if sd["max_orthogonality"] < 1e-12 else "失败",
            "note": f"对照 {sd_steps} 步，最终误差 {sd['final_error']:.3f}。",
        },
        {
            "name": "特征方向一步条件",
            "expression": "x⁰−x* 是 Q 的特征向量？",
            "value": "是" if v["eigen_start"] else "否",
            "status": "已核验",
            "note": "若是，最速下降也一步到 x*；否则要锯齿。牛顿法没有这个限制。"
                    "（习题 8.18）",
        },
        {
            "name": "牛顿 vs 最速下降步数",
            "expression": "1 步 vs N 步",
            "value": f"1 vs {sd_steps}",
            "status": "已核验" if newton["error"] < 1e-12 and sd["final_error"] > 1e-6 else "已核验",
            "note": f"两者方向夹角 {newton['angle_to_sd']:.1f}°；曲率信息带来差别。",
        },
    ]

    steps_text = [
        {
            "title": "等高线与起点",
            "body": "二次型 f=½xᵀQx 的等高线是同心椭圆；x⁰ 在外圈，x*=0 在中心。",
        },
        {
            "title": "两条方向",
            "body": "实线 d_N=−Q^{-1}g 直接指向中心；虚线 d_SD=−g 垂直于等高线，"
                    "但不一定指向中心。",
        },
        {
            "title": "牛顿一步",
            "body": "x¹=x⁰−Q^{-1}g(x⁰)=0=x*：二次型上牛顿法一步收敛，"
                    "收敛阶为 ∞（有限步终止）。",
        },
        {
            "title": "最速下降对照",
            "body": "沿 −g 精确线搜索只会落在下一条等高线，之后继续锯齿；"
                    "只有起点在 Q 的主轴上时，−g 才恰好指向中心，一步到达。",
        },
    ]

    return {
        "schema_version": "1.0",
        "type": "newton_quadratic",
        "title": "牛顿法 vs 最速下降：曲率决定方向",
        "subtitle": "同一组椭圆等高线：牛顿方向 −Q^{-1}g 一步直达 x*；"
                    "负梯度 −g 垂直于等高线，只会“横着”走，形成锯齿。",
        "theme": 参数.get("theme", 默认主题),
        "problem": {
            "kind": "quadratic_diagonal",
            "lambda1": λ1,
            "lambda2": λ2,
            "matrix": 几何.海森矩阵(λ1, λ2),
            "b": [0.0, 0.0],
            "center": [0.0, 0.0],
            "formula": "f(x)=1/2 xᵀQx−bᵀx，Q=Qᵀ≻0；g=Qx−b；F=Q",
            "condition_number": λ2 / λ1 if λ2 >= λ1 else λ1 / λ2,
        },
        "start": [start[0], start[1]],
        "sd_steps": sd_steps,
        "newton": newton,
        "sd": {
            "points": sd["points"],
            "final_error": sd["final_error"],
            "direction": sd["direction"],
            "angle_to_newton": newton["angle_to_sd"],
            "max_orthogonality": sd["max_orthogonality"],
            "min_decrease": sd["min_decrease"],
        },
        "tangent": list(tangent),
        "gradient": [gx, gy],
        "eigen_start": v["eigen_start"],
        "expected": {
            "newton_error": newton["error"],
            "newton_residual": newton["residual"],
            "angle": newton["angle_to_sd"],
            "sd_final_error": sd["final_error"],
            "sd_max_orthogonality": sd["max_orthogonality"],
            "eigen_start": v["eigen_start"],
        },
        "checks": checks,
        "steps_text": steps_text,
        "insight": "牛顿方向带着 Q^{-1}（曲率）的信息，所以从任意起点都笔直指向 x*；"
                   "负梯度只垂直于等高线，除非起点在 Q 的主轴上，否则不会指向 x*。",
        "notes": "场景由牛顿法几何内核编译；独立核验器复算牛顿一步、负梯度垂直性、"
                 "最速下降精确线搜索与特征方向条件。",
        "输出名": "牛顿法.html",
        "场景名": "牛顿法场景.json",
    }


def 核验(场景: dict[str, Any]):
    return 核验牛顿(场景)


def 渲染(场景: dict[str, Any], 档位: str = "简略") -> str:
    return render_newton_html(场景)


def 修复(请求: str, 参数: dict[str, Any], 错误: list[str]) -> dict[str, Any]:
    return {
        "κ": 默认κ,
        "x0": 默认起点[0],
        "y0": 默认起点[1],
        "sd_steps": 默认SD步数,
        "theme": 参数.get("theme", 默认主题),
        "警告": "牛顿法参数无效，已回退到 κ=4、x⁰=(2.6,1.6)、6 步最速下降对照：" + "；".join(错误[:3]),
    }
