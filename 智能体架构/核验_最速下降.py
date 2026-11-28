"""最速下降场景的独立核验。

从 λ₁、λ₂、起点和步数重新算整条路径，不直接相信场景里的 iterates：
- 每步 α_k = (g_k·g_k)/(g_k·A g_k)；
- 相邻梯度正交；
- f 严格下降；
- 落点在新等值线上（上一条线段与新等高线相切）；
- 数值扰动验证精确线搜索的极小性；
- 梯度公式与中心差分一致。
"""
from __future__ import annotations

import math
from typing import Any

import 最速下降几何 as 几何
from 数据模型 import 核验报告, 核验项
from 配置 import 状态_已核验, 状态_失败


def 核验(场景: dict[str, Any]) -> 核验报告:
    report = 核验报告()
    try:
        λ1 = float(场景["problem"]["lambda1"])
        λ2 = float(场景["problem"]["lambda2"])
        x0 = (float(场景["start"][0]), float(场景["start"][1]))
        steps = int(场景["steps"])
    except Exception as exc:
        report.项目.append(核验项("读取场景参数", "problem/start/steps", None,
                                 状态_失败, str(exc)))
        return report

    if not (λ1 > 0 and λ2 > 0 and steps >= 1):
        report.项目.append(核验项("参数范围", "λ>0, steps≥1", None,
                                 状态_失败, "参数非法。"))
        return report

    v = 几何.验证(λ1, λ2, x0, steps)
    序列 = v["sequence"]
    声明 = 场景.get("iterates", [])

    # 1. 路径长度与逐点数值一致
    最大点误差 = 0.0
    最大α误差 = 0.0
    字段错误 = []
    if not (isinstance(声明, list) and len(声明) == len(序列)):
        字段错误.append(f"iterates 长度：声明 {len(声明) if isinstance(声明, list) else '?'}，复算 {len(序列)}")
    else:
        for k, (a, b) in enumerate(zip(声明, 序列)):
            for key in ("x", "y", "f"):
                if key not in a:
                    字段错误.append(f"iterates[{k}] 缺少 {key}")
                    continue
                最大点误差 = max(最大点误差, abs(float(a[key]) - float(b[key])))
            if k < steps:
                α = 几何.精确步长(b["x"], b["y"], λ1, λ2)
                最大α误差 = max(最大α误差, abs(float(a.get("alpha", 0.0)) - α))
    report.项目.append(核验项(
        "路径逐点复算",
        "x_k, f_k, α_k",
        f"点误差 {最大点误差:.1e}；α 误差 {最大α误差:.1e}",
        状态_已核验 if 最大点误差 < 1e-10 and 最大α误差 < 1e-10 and not 字段错误 else 状态_失败,
        "；".join(字段错误) or "与独立迭代一致。",
    ))

    # 2. 相邻梯度正交
    report.项目.append(核验项(
        "相邻梯度正交",
        "max |g_{k+1}·g_k|/(‖g_{k+1}‖‖g_k‖)",
        f"{v['max_orthogonality']:.1e}",
        状态_已核验 if v["max_orthogonality"] < 1e-12 else 状态_失败,
        f"对应夹角误差约 {v['max_orthogonality_deg_error']:.1e}°。",
    ))

    # 3. f 严格下降
    report.项目.append(核验项(
        "函数值严格下降",
        "f(x_{k+1}) < f(x_k)",
        f"min(f_k−f_{k+1})={v['min_decrease']:.2e}",
        状态_已核验 if v["min_decrease"] > 0 else 状态_失败,
        "每一步精确线搜索都取到该方向的最小值。",
    ))

    # 4. 落点在新等值线上 / 上一条线段与新等高线相切
    report.项目.append(核验项(
        "落点在新等值线上",
        "g_k·(x_k−x_{k-1})=0",
        f"{v['max_tangency_error']:.1e}",
        状态_已核验 if v["max_tangency_error"] < 1e-10 else 状态_失败,
        "上一条线段在 x_k 与 C_k 相切，下一条线段沿 C_k 法向。",
    ))

    # 5. 数值线搜索极小
    report.项目.append(核验项(
        "数值线搜索极小",
        "f(x_k−(α_k±δ)g_k) ≥ f(x_{k+1})",
        f"{v['max_line_search_error']:.1e}",
        状态_已核验 if v["max_line_search_error"] < 1e-12 else 状态_失败,
        "在 α_k 左右取三种扰动，函数值均不更小。",
    ))

    # 6. 梯度公式 vs 数值差分
    最大梯度误差 = 0.0
    for it in 序列[:min(3, len(序列))]:
        x, y = it["x"], it["y"]
        a = 几何.目标梯度(x, y, λ1, λ2)
        h = 1e-6
        num = (
            (几何.目标值(x + h, y, λ1, λ2) - 几何.目标值(x - h, y, λ1, λ2)) / (2 * h),
            (几何.目标值(x, y + h, λ1, λ2) - 几何.目标值(x, y - h, λ1, λ2)) / (2 * h),
        )
        最大梯度误差 = max(最大梯度误差, abs(a[0] - num[0]), abs(a[1] - num[1]))
    report.项目.append(核验项(
        "梯度公式",
        "∇f=(λ₁x, λ₂y) vs 中心差分",
        f"{最大梯度误差:.1e}",
        状态_已核验 if 最大梯度误差 < 1e-5 else 状态_失败,
        "前几个迭代点上的比对。",
    ))

    # 7. 与场景声明对齐
    expected = 场景.get("expected", {})
    try:
        ok = (abs(float(expected.get("max_orthogonality", 9)) - v["max_orthogonality"]) < 1e-9
              and abs(float(expected.get("final_norm", 9)) - v["final_norm"]) < 1e-9
              and abs(float(expected.get("condition_number", 9)) - v["condition_number"]) < 1e-9)
    except Exception:
        ok = False
    report.项目.append(核验项(
        "Scene 声明一致性",
        "max_orthogonality / final_norm / κ",
        "一致" if ok else "不一致",
        状态_已核验 if ok else 状态_失败,
        "与独立复算一致。" if ok else "声明与复算矛盾。",
    ))

    return report
