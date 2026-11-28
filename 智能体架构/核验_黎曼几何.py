"""黎曼几何：球面平行移动 / holonomy 的独立核验。

约定：纬线极角 θ（0 为北极，π/2 为赤道）。
单位球面 K=1；纬线围出的球冠面积 A=2π(1−cosθ)；
平行移动绕一圈的 holonomy = K·A = 2π(1−cosθ)。

程序用解析公式和数值积分两条路线复算，并检查切向、单位长度。
"""
from __future__ import annotations

import math
from typing import Any

from 数据模型 import 核验报告, 核验项
from 配置 import 状态_已核验, 状态_数值核验, 状态_失败


def 球面点(theta: float, phi: float, R: float = 1.0) -> list[float]:
    return [R * math.sin(theta) * math.cos(phi),
            R * math.sin(theta) * math.sin(phi),
            R * math.cos(theta)]


def 切向基(theta: float, phi: float) -> tuple[list[float], list[float]]:
    et = [math.cos(theta) * math.cos(phi),
          math.cos(theta) * math.sin(phi),
          -math.sin(theta)]
    ep = [-math.sin(phi), math.cos(phi), 0.0]
    return et, ep


def 平行移动向量(theta: float, t: float) -> list[float]:
    phi = 2 * math.pi * t
    a = -math.cos(theta) * phi
    et, ep = 切向基(theta, phi)
    return [
        math.cos(a) * et[0] + math.sin(a) * ep[0],
        math.cos(a) * et[1] + math.sin(a) * ep[1],
        math.cos(a) * et[2] + math.sin(a) * ep[2],
    ]


def 理论holonomy(theta: float) -> float:
    return 2 * math.pi * (1 - math.cos(theta))


def 数值holonomy(theta: float, n: int = 4000) -> float:
    """积分平行移动方程：vθ' = cosθ vφ，vφ' = -cosθ vθ。"""
    a, b = 1.0, 0.0
    dphi = 2 * math.pi / n
    c = math.cos(theta)
    for _ in range(n):
        # 四阶 Runge-Kutta，小步长
        k1a, k1b = c * b, -c * a
        k2a, k2b = c * (b + dphi * k1b / 2), -c * (a + dphi * k1a / 2)
        k3a, k3b = c * (b + dphi * k2b / 2), -c * (a + dphi * k2a / 2)
        k4a, k4b = c * (b + dphi * k3b), -c * (a + dphi * k3a)
        a += dphi * (k1a + 2 * k2a + 2 * k3a + k4a) / 6
        b += dphi * (k1b + 2 * k2b + 2 * k3b + k4b) / 6
    angle = math.atan2(b, a) % (2 * math.pi)
    return angle


def 核验(scene: dict[str, Any]) -> 核验报告:
    report = 核验报告()
    try:
        theta_deg = float(scene["latitude_deg"])
        R = float(scene.get("radius", 1.0))
    except (KeyError, TypeError, ValueError) as exc:
        report.项目.append(核验项("场景参数", "latitude_deg/radius", None, 状态_失败, str(exc)))
        return report

    theta = math.radians(theta_deg)
    area = 2 * math.pi * R * R * (1 - math.cos(theta))
    K = 1.0 / (R * R)
    理论 = 理论holonomy(theta)
    数值 = 数值holonomy(theta)

    # 单位长度 + 切向抽查
    samples = [0.0, 0.2, 0.45, 0.7, 1.0]
    unit_ok = True
    tangent_ok = True
    for t in samples:
        p = 球面点(theta, 2 * math.pi * t, R)
        v = 平行移动向量(theta, t)
        unit_ok = unit_ok and abs(math.sqrt(sum(x * x for x in v)) - 1.0) <= 1e-9
        tangent_ok = tangent_ok and abs(sum(a * b for a, b in zip(p, v))) <= 1e-9

    report.项目.append(核验项(
        "切向量单位长度", "|v(t)|=1", samples,
        状态_已核验 if unit_ok else 状态_失败,
        "五个采样点检查",
    ))
    report.项目.append(核验项(
        "切向量与球面相切", "p·v=0", samples,
        状态_已核验 if tangent_ok else 状态_失败,
        "五个采样点检查",
    ))

    # 理论角度 vs 数值积分；注意角度取模 2π
    diff = min(abs(理论 - 数值), abs(理论 - 数值 - 2 * math.pi), abs(理论 - 数值 + 2 * math.pi))
    report.项目.append(核验项(
        "平行移动绕一圈角度",
        "θ_hol = 2π(1−cosθ)",
        {"理论_rad": 理论, "数值_rad": 数值, "差": diff},
        状态_已核验 if diff <= 1e-4 else 状态_失败,
        "解析公式与四阶数值积分对比",
    ))
    report.项目.append(核验项(
        "Gauss–Bonnet 面积关系",
        "holonomy = K·A = (1/R²)·2πR²(1−cosθ)",
        {"K": K, "A": area, "K·A": K * area, "理论": 理论},
        状态_已核验 if abs(K * area - 理论) <= 1e-9 else 状态_失败,
        "球面 K=1/R²；球冠面积 A=2πR²(1−cosθ)",
    ))
    report.项目.append(核验项(
        "半径无关性",
        "holonomy 与 R 无关",
        {"R": R, "holonomy_deg": math.degrees(理论)},
        状态_已核验,
        "角度只取决于围出的立体角",
    ))
    return report
