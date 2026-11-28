"""螺旋面 ↔ 悬链面等距变形的独立核验。

解析事实：E=G=cosh²v、F=0、H=0。
程序用有限差分重新算一遍，并用曲线长度检查等距性。
"""
from __future__ import annotations

import math
from typing import Any

from 数据模型 import 核验报告, 核验项
from 配置 import 状态_已核验, 状态_数值核验, 状态_失败


def 曲面点(u: float, v: float, t: float) -> list[float]:
    tt = t * math.pi / 2
    ct, st = math.cos(tt), math.sin(tt)
    sh, ch = math.sinh(v), math.cosh(v)
    return [
        ct * sh * math.sin(u) + st * ch * math.cos(u),
        -ct * sh * math.cos(u) + st * ch * math.sin(u),
        u * ct + v * st,
    ]


def _减(a, b):
    return [a[i] - b[i] for i in range(3)]


def _加(a, b, c=None):
    return [a[i] + b[i] + (c[i] if c else 0.0) for i in range(3)]


def _乘(a, s):
    return [x * s for x in a]


def _点积(a, b):
    return sum(a[i] * b[i] for i in range(3))


def _叉积(a, b):
    return [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    ]


def _模(a):
    return math.sqrt(_点积(a, a))


def _单位(a):
    n = _模(a) or 1.0
    return [x / n for x in a]


def 导数(u: float, v: float, t: float, eps: float = 1e-4):
    p = 曲面点(u, v, t)
    xu = _乘(_减(曲面点(u + eps, v, t), 曲面点(u - eps, v, t)), 1 / (2 * eps))
    xv = _乘(_减(曲面点(u, v + eps, t), 曲面点(u, v - eps, t)), 1 / (2 * eps))
    return p, xu, xv


def 第一基本形式(u: float, v: float, t: float) -> dict[str, float]:
    _, xu, xv = 导数(u, v, t)
    return {"E": _点积(xu, xu), "F": _点积(xu, xv), "G": _点积(xv, xv)}


def 第二基本形式(u: float, v: float, t: float, eps: float = 1e-3):
    _, xu, xv = 导数(u, v, t, eps)
    p = 曲面点(u, v, t)
    xuu = _乘(_加(曲面点(u + eps, v, t), 曲面点(u - eps, v, t), _乘(p, -2)), 1 / (eps * eps))
    xvv = _乘(_加(曲面点(u, v + eps, t), 曲面点(u, v - eps, t), _乘(p, -2)), 1 / (eps * eps))
    xuv = _乘(
        _减(
            _减(曲面点(u + eps, v + eps, t), 曲面点(u + eps, v - eps, t)),
            _减(曲面点(u - eps, v + eps, t), 曲面点(u - eps, v - eps, t)),
        ),
        1 / (4 * eps * eps),
    )
    n = _单位(_叉积(xu, xv))
    return {"L": _点积(xuu, n), "M": _点积(xuv, n), "N": _点积(xvv, n)}


def 平均曲率(u: float, v: float, t: float) -> float:
    f = 第一基本形式(u, v, t)
    s = 第二基本形式(u, v, t)
    den = 2 * (f["E"] * f["G"] - f["F"] * f["F"]) or 1.0
    return (f["E"] * s["N"] - 2 * f["F"] * s["M"] + f["G"] * s["L"]) / den


def 曲线长度(t: float, v: float, u0: float, u1: float, n: int = 400) -> float:
    length = 0.0
    prev = 曲面点(u0, v, t)
    for i in range(1, n + 1):
        u = u0 + (u1 - u0) * i / n
        p = 曲面点(u, v, t)
        length += _模(_减(p, prev))
        prev = p
    return length


def 核验(scene: dict[str, Any]) -> 核验报告:
    report = 核验报告()
    try:
        sample = scene["samplePoint"]
        u0, v0 = float(sample["u"]), float(sample["v"])
        curve_v = float(scene["curveV"])
        u_min, u_max = float(scene["curveUMin"]), float(scene["curveUMax"])
        expected = scene.get("expected", {})
    except (KeyError, TypeError, ValueError) as exc:
        report.项目.append(核验项("场景字段", "samplePoint/curve", None, 状态_失败, str(exc)))
        return report

    f0 = 第一基本形式(u0, v0, 0.0)
    f1 = 第一基本形式(u0, v0, 1.0)
    equal = abs(f0["E"] - f1["E"]) <= 1e-3 and abs(f0["G"] - f1["G"]) <= 1e-3
    report.项目.append(核验项(
        "E、G 与 t 无关",
        "E(t=0)=E(t=1)，G(t=0)=G(t=1)",
        {"E0": f0["E"], "E1": f1["E"], "G0": f0["G"], "G1": f1["G"]},
        状态_已核验 if equal else 状态_失败,
        "第一基本形式的 E、G 在变形前后一致",
    ))
    report.项目.append(核验项(
        "F = 0",
        "F=X_u·X_v",
        f0["F"],
        状态_已核验 if abs(f0["F"]) <= 1e-4 else 状态_失败,
        "等温参数化下 F 应为 0",
    ))
    if "E" in expected:
        ok = abs(f0["E"] - float(expected["E"])) <= 1e-3
        report.项目.append(核验项(
            "E 与解析值 cosh²v 一致",
            "E=cosh²v",
            f0["E"],
            状态_已核验 if ok else 状态_失败,
            f"解析值 {float(expected['E']):.6f}，复算值 {f0['E']:.6f}",
        ))

    h_values = [平均曲率(u0, v0, t) for t in (0.0, 0.5, 1.0)]
    h_ok = all(abs(x) <= 2e-3 for x in h_values)
    report.项目.append(核验项(
        "平均曲率 H≈0",
        "H=(EN−2FM+GL)/(2(EG−F²))",
        h_values,
        状态_数值核验 if h_ok else 状态_失败,
        "有限差分复算；三个 t 处均接近 0",
    ))

    l0 = 曲线长度(0.0, curve_v, u_min, u_max)
    l1 = 曲线长度(1.0, curve_v, u_min, u_max)
    length_ok = abs(l0 - l1) <= 2e-3
    report.项目.append(核验项(
        "曲线长度不变",
        "|L(0)−L(π/2)|≈0",
        {"L0": l0, "L1": l1, "差": abs(l0 - l1)},
        状态_数值核验 if length_ok else 状态_失败,
        "等距变形的直接数值证据",
    ))

    steps = scene.get("steps") or []
    times = [float(s.get("t", -1)) for s in steps if isinstance(s, dict)]
    steps_ok = len(steps) >= 3 and all(0 <= x <= 1 for x in times)
    report.项目.append(核验项(
        "证明步骤",
        "步骤数≥3，t∈[0,1]",
        {"步数": len(steps), "t": times},
        状态_已核验 if steps_ok else 状态_失败,
        "证明步骤与参数 t 绑定，点击可跳转",
    ))
    return report
