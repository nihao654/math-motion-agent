"""拓扑曲面的独立核验。

核验两件事：
1. 场景声明的 χ / 可定向性 / 边界数是否符合标准曲面；
2. Möbius 带沿中线走一圈后法向量是否真的反向（点积 = −1）。
"""
from __future__ import annotations

import math
from typing import Any

from 数据模型 import 核验报告, 核验项
from 配置 import 状态_已核验, 状态_失败

标准事实 = {
    "mobius": {"chi": "0", "orientable": "否", "boundary": "1", "genus": "—（非定向）"},
    "klein": {"chi": "0", "orientable": "否", "boundary": "0", "genus": "—（非定向）"},
    "torus": {"chi": "0", "orientable": "是", "boundary": "0", "genus": "1"},
    "sphere": {"chi": "2", "orientable": "是", "boundary": "0", "genus": "0"},
}


def 克莱因点(u: float, v: float, R: float = 2.2) -> list[float]:
    """figure-8 浸入的 Klein 瓶参数方程。"""
    c, s = math.cos(u / 2), math.sin(u / 2)
    rad = R + c * math.sin(v) - s * math.sin(2 * v)
    return [
        rad * math.cos(u),
        rad * math.sin(u),
        s * math.sin(v) + c * math.sin(2 * v),
    ]


def 克莱因法向量(u: float, v: float, R: float = 2.2, h: float = 1e-5) -> list[float]:
    """数值法向量；用于验证绕闭合回路一周后的方向翻转。"""
    pu = [
        (克莱因点(u + h, v, R)[i] - 克莱因点(u - h, v, R)[i]) / (2 * h)
        for i in range(3)
    ]
    pv = [
        (克莱因点(u, v + h, R)[i] - 克莱因点(u, v - h, R)[i]) / (2 * h)
        for i in range(3)
    ]
    n = [
        pu[1] * pv[2] - pu[2] * pv[1],
        pu[2] * pv[0] - pu[0] * pv[2],
        pu[0] * pv[1] - pu[1] * pv[0],
    ]
    norm = math.hypot(*n) or 1.0
    return [x / norm for x in n]


def 莫比乌斯法向量(u: float, R: float = 2.3) -> list[float]:
    ru = [-R * math.sin(u), R * math.cos(u), 0.0]
    rv = [
        math.cos(u / 2) * math.cos(u),
        math.cos(u / 2) * math.sin(u),
        math.sin(u / 2),
    ]
    n = [
        ru[1] * rv[2] - ru[2] * rv[1],
        ru[2] * rv[0] - ru[0] * rv[2],
        ru[0] * rv[1] - ru[1] * rv[0],
    ]
    norm = math.hypot(*n) or 1.0
    return [x / norm for x in n]


def 核验(scene: dict[str, Any]) -> 核验报告:
    report = 核验报告()
    surfaces = scene.get("surfaces") or {}
    if not isinstance(surfaces, dict) or not surfaces:
        report.项目.append(核验项("曲面集合", "surfaces", None, 状态_失败, "没有曲面"))
        return report

    for key, surface in surfaces.items():
        kind = surface.get("kind")
        expected = 标准事实.get(kind)
        if expected is None:
            report.项目.append(核验项(f"曲面 {key}", "标准拓扑事实", kind, 状态_失败, "未知曲面类型"))
            continue
        facts = surface.get("facts") or {}
        for field, want in expected.items():
            got = str(facts.get(field))
            report.项目.append(核验项(
                f"{key}.{field}",
                f"标准值 {want}",
                got,
                状态_已核验 if got == want else 状态_失败,
                f"{key} 的 {field}：声明={got}，标准={want}",
            ))
        for field in ("R", "r", "w", "radius"):
            if field in surface:
                value = surface[field]
                ok = isinstance(value, (int, float)) and math.isfinite(float(value)) and float(value) > 0
                report.项目.append(核验项(
                    f"{key}.{field}",
                    ">0",
                    value,
                    状态_已核验 if ok else 状态_失败,
                    "曲面参数必须为正",
                ))

    if "mobius" in surfaces:
        R = float(surfaces["mobius"].get("R", 2.3))
        n0 = 莫比乌斯法向量(0.0, R)
        n1 = 莫比乌斯法向量(2 * math.pi, R)
        dot = sum(a * b for a, b in zip(n0, n1))
        report.项目.append(核验项(
            "Möbius 法向量翻转",
            "n(0)·n(2π) = −1",
            dot,
            状态_已核验 if abs(dot + 1.0) <= 1e-9 else 状态_失败,
            f"n(0)={[round(x, 3) for x in n0]}，n(2π)={[round(x, 3) for x in n1]}",
        ))

    if "klein" in surfaces:
        R = float(surfaces["klein"].get("R", 2.2))
        u0, v0 = 0.7, 0.45
        n0 = 克莱因法向量(u0, v0, R)
        n1 = 克莱因法向量(u0 + 2 * math.pi, -v0, R)
        dot = sum(a * b for a, b in zip(n0, n1))
        p0 = 克莱因点(u0, v0, R)
        p1 = 克莱因点(u0 + 2 * math.pi, -v0, R)
        close_error = max(abs(a - b) for a, b in zip(p0, p1))
        report.项目.append(核验项(
            "Klein 闭合回路法向量翻转",
            "p(u,v)=p(u+2π,−v)，n(u,v)·n(u+2π,−v)=−1",
            f"dot={dot:.6f}，闭合误差={close_error:.1e}",
            状态_已核验 if close_error < 1e-9 and abs(dot + 1.0) <= 1e-6 else 状态_失败,
            "沿 (u,v)→(u+2π,−v) 走一圈回到同一点，法向量反向：Klein 瓶只有一个面。",
        ))
    return report
