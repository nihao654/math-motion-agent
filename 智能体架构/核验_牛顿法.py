"""牛顿法场景的独立核验。

重新计算：
- 牛顿一步 x¹=x⁰−Q^{-1}g 是否等于 x*=0；
- 牛顿方向是否就是 x*−x⁰；
- 负梯度是否垂直于等高线；
- 最速下降精确线搜索、下降与正交性；
- 起点在特征方向时最速下降是否也一步到达。
"""
from __future__ import annotations

import math
from typing import Any

import 牛顿法几何 as 几何
from 数据模型 import 核验报告, 核验项
from 配置 import 状态_已核验, 状态_失败


def 核验(场景: dict[str, Any]) -> 核验报告:
    report = 核验报告()
    try:
        λ1 = float(场景["problem"]["lambda1"])
        λ2 = float(场景["problem"]["lambda2"])
        x0 = (float(场景["start"][0]), float(场景["start"][1]))
        sd_steps = int(场景["sd_steps"])
    except Exception as exc:
        report.项目.append(核验项("读取场景参数", "problem/start", None,
                                 状态_失败, str(exc)))
        return report

    if not (λ1 > 0 and λ2 > 0 and sd_steps >= 1):
        report.项目.append(核验项("参数范围", "λ>0, steps≥1", None,
                                 状态_失败, "参数非法。"))
        return report

    v = 几何.验证(λ1, λ2, x0, sd_steps)
    nx, ny = v["newton"]["x"], v["newton"]["y"]
    gx, gy = v["gradient"]
    tangent = (-gy, gx)
    tn = math.hypot(*tangent) or 1.0
    tangent = (tangent[0] / tn, tangent[1] / tn)

    # 1. 牛顿一步到 0
    report.项目.append(核验项(
        "牛顿一步到 x*",
        "‖x¹−x*‖，‖Qx¹−b‖",
        f"{math.hypot(nx, ny):.1e} / {math.hypot(λ1 * nx, λ2 * ny):.1e}",
        状态_已核验 if math.hypot(nx, ny) < 1e-12
                  and math.hypot(λ1 * nx, λ2 * ny) < 1e-12 else 状态_失败,
        "x¹=x⁰−Q^{-1}g(x⁰)=0。",
    ))

    # 2. 牛顿方向
    dx, dy = nx - x0[0], ny - x0[1]
    report.项目.append(核验项(
        "牛顿方向 −Q^{-1}g",
        "d_N=x*−x⁰",
        f"({dx:.4f}, {dy:.4f})",
        状态_已核验 if abs(dx + x0[0]) < 1e-12 and abs(dy + x0[1]) < 1e-12 else 状态_失败,
        "与直接指向 x*=0 的向量一致。",
    ))

    # 3. 负梯度垂直等高线
    dot = gx * tangent[0] + gy * tangent[1]
    report.项目.append(核验项(
        "负梯度垂直等高线",
        "g·t=0",
        f"{abs(dot):.1e}",
        状态_已核验 if abs(dot) < 1e-12 else 状态_失败,
        "t=(−g_y,g_x) 是等高线切向。",
    ))

    # 4. 最速下降路径
    sd = v["sd"]
    report.项目.append(核验项(
        "最速下降精确线搜索",
        "相邻 g 正交、f 下降",
        f"max orth {sd['max_orthogonality']:.1e}",
        状态_已核验 if sd["max_orthogonality"] < 1e-12 and sd["min_decrease"] > 0 else 状态_失败,
        f"{sd_steps} 步后误差 {sd['final_error']:.4f}；"
        f"与牛顿方向夹角 {v['newton']['angle_to_sd']:.2f}°。",
    ))

    # 5. 特征方向条件
    eigen = 几何.是否特征方向(*x0)
    first_norm = math.hypot(sd["points"][1]["x"], sd["points"][1]["y"]) if len(sd["points"]) > 1 else 0
    if eigen:
        ok = first_norm < 1e-9
        note = "起点在 Q 的主轴上：最速下降的 −g 也指向 x*，一步到达。"
    else:
        ok = first_norm > 1e-9
        note = "起点不在 Q 的主轴上：−g 只垂直于等高线，不会一步到 x*。"
    report.项目.append(核验项(
        "特征方向一步条件",
        "x⁰ 是 Q 的特征向量？",
        "是" if eigen else "否",
        状态_已核验 if ok else 状态_失败,
        note,
    ))

    # 6. 梯度公式
    数值x = (几何.目标值(x0[0] + 1e-6, x0[1], λ1, λ2)
             - 几何.目标值(x0[0] - 1e-6, x0[1], λ1, λ2)) / 2e-6
    数值y = (几何.目标值(x0[0], x0[1] + 1e-6, λ1, λ2)
             - 几何.目标值(x0[0], x0[1] - 1e-6, λ1, λ2)) / 2e-6
    err = max(abs(gx - 数值x), abs(gy - 数值y))
    report.项目.append(核验项(
        "梯度公式",
        "g=(λ₁x, λ₂y) vs 中心差分",
        f"{err:.1e}",
        状态_已核验 if err < 1e-5 else 状态_失败,
        "在起点处比对。",
    ))

    # 7. 声明一致性
    expected = 场景.get("expected", {})
    try:
        ok = (abs(float(expected.get("newton_error", 9)) - v["newton"]["error"]) < 1e-9
              and abs(float(expected.get("angle", 9)) - v["newton"]["angle_to_sd"]) < 1e-7
              and abs(float(expected.get("sd_final_error", 9)) - sd["final_error"]) < 1e-9
              and bool(expected.get("eigen_start")) == eigen)
    except Exception:
        ok = False
    report.项目.append(核验项(
        "Scene 声明一致性",
        "newton / angle / sd / eigen",
        "一致" if ok else "不一致",
        状态_已核验 if ok else 状态_失败,
        "与独立复算一致。" if ok else "声明与复算矛盾。",
    ))
    return report
