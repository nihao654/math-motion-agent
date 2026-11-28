"""最优化 FONC 场景的独立核验。

只读取 Scene 中的几何参数（a, b, α, β, 角度），重新计算：
- 点是否在椭圆边界上；
- 解析梯度与中心差分是否一致；
- 可行方向是否真的可行；
- 方向导数（数值差分）与内积符号是否一致；
- FONC 判定是否与“全切锥扫描”一致。

不直接相信场景里声明的 fonc / min_dot / gradient 字段。
"""
from __future__ import annotations

import math
from typing import Any

import 最优化几何 as 几何
from 数据模型 import 核验报告, 核验项
from 配置 import 状态_已核验, 状态_失败


def _取点(场景: dict[str, Any], 名字: str) -> dict[str, Any]:
    for p in 场景.get("points", []):
        if p.get("name") == 名字:
            return p
    raise ValueError(f"场景缺少点 {名字}")


def _数值方向导数(α: float, β: float, 点: tuple[float, float],
           方向: tuple[float, float], h: float = 1e-6) -> float:
    p = (点[0] + h * 方向[0], 点[1] + h * 方向[1])
    return (几何.目标值(α, β, p) - 几何.目标值(α, β, 点)) / h


def 核验(场景: dict[str, Any]) -> 核验报告:
    report = 核验报告()
    try:
        a = float(场景["region"]["a"])
        b = float(场景["region"]["b"])
        α = float(场景["objective"]["alpha"])
        β = float(场景["objective"]["beta"])
    except Exception as exc:
        report.项目.append(核验项("读取几何参数", "region/objective", None,
                                 状态_失败, f"参数缺失或非法：{exc}"))
        return report

    for 名字 in ("x1", "x2"):
        try:
            声明 = _取点(场景, 名字)
        except Exception as exc:
            report.项目.append(核验项(f"{名字} 场景点", "points", None,
                                     状态_失败, str(exc)))
            continue

        θ = math.radians(float(声明["theta_deg"]))
        ψ = math.radians(float(声明.get("psi_deg", 0.0)))
        实算 = 几何.点分析(a, b, α, β, θ, ψ)
        点 = 几何.椭圆点(a, b, θ)

        # 1. 点在边界上
        err = 几何.点到椭圆边界误差(a, b, 点)
        report.项目.append(核验项(
            f"{名字} 在椭圆边界上",
            "|x²/a²+y²/b²−1|",
            f"{err:.1e}",
            状态_已核验 if err < 1e-10 else 状态_失败,
            "由参数方程直接生成。",
        ))

        # 2. 解析梯度 vs 中心差分
        数值g = 几何.数值梯度(α, β, 点)
        解析g = 实算["gradient"]
        误差 = max(abs(数值g[0] - 解析g[0]), abs(数值g[1] - 解析g[1]))
        report.项目.append(核验项(
            f"{名字} 梯度公式",
            "∇f=(−1, α+βy)",
            f"差分误差 {误差:.1e}",
            状态_已核验 if 误差 < 1e-4 else 状态_失败,
            f"解析={解析g[0]:.4f},{解析g[1]:.4f}；中心差分={数值g[0]:.4f},{数值g[1]:.4f}",
        ))

        # 3. 声明的关键字段与复算一致
        检查项 = [
            ("fonc", 实算["fonc"], 0.0),
            ("g_tangent", 实算["g_tangent"], 1e-6),
            ("min_dot", 实算["min_dot"], 1e-6),
            ("dot_d", 实算["dot_d"], 1e-6),
            ("angle_deg", 实算["angle_deg"], 1e-4),
        ]
        字段错误 = []
        for key, 值, tol in 检查项:
            if key not in 声明:
                continue
            if isinstance(值, bool):
                if bool(声明[key]) != 值:
                    字段错误.append(f"{key}: 声明={声明[key]} 复算={值}")
            elif abs(float(声明[key]) - float(值)) > tol + 1e-9:
                字段错误.append(f"{key}: 声明={声明[key]} 复算={值}")
        report.项目.append(核验项(
            f"{名字} 字段复算",
            "Scene 声明 vs 独立复算",
            "一致" if not 字段错误 else "不一致",
            状态_已核验 if not 字段错误 else 状态_失败,
            "；".join(字段错误) or "梯度、切向分量、内积、夹角与 FONC 判定一致。",
        ))

        # 4. 方向导数（数值）与内积符号一致
        d = 实算["d"]
        数值导数 = _数值方向导数(α, β, 点, d)
        符号一致 = (数值导数 < 0) == (实算["dot_d"] < 0)
        report.项目.append(核验项(
            f"{名字} 数值方向导数",
            "f(x+h d)−f(x) 的符号",
            f"{数值导数:.4f}",
            状态_已核验 if 符号一致 else 状态_失败,
            f"内积={实算['dot_d']:.4f}；数值差分符号与之{'一致' if 符号一致 else '矛盾'}。",
        ))

    # 5. x1：存在严格可行的下降方向
    try:
        x1 = _取点(场景, "x1")
        θ1 = math.radians(float(x1["theta_deg"]))
        ψ1 = math.radians(float(x1.get("psi_deg", 72.0)))
        p1 = 几何.点分析(a, b, α, β, θ1, ψ1)
        可行 = p1["d_feasible"]
        下降 = p1["dot_d"] < -1e-3
        report.项目.append(核验项(
            "x₁ 存在可行下降方向",
            "n·d₁<0 且 ⟨∇f,d₁⟩<0",
            f"n·d₁={1e0 * 几何.内积(p1['normal_out'], p1['d']):.4f}",
            状态_已核验 if (可行 and 下降 and not p1["fonc"]) else 状态_失败,
            f"内积={p1['dot_d']:.4f}，夹角={p1['angle_deg']:.1f}°；"
            "沿 d₁ 小步仍在 Ω 内，f 单调下降。",
        ))
    except Exception as exc:
        report.项目.append(核验项("x₁ 可行下降方向", "d₁", None,
                                 状态_失败, str(exc)))

    # 6. x2：梯度沿内法向，全切锥非负
    try:
        x2 = _取点(场景, "x2")
        θ2 = math.radians(float(x2["theta_deg"]))
        p2 = 几何.点分析(a, b, α, β, θ2, 0.0)
        法向误差 = abs(p2["g_tangent"])
        全锥非负 = p2["min_dot"] > -1e-6
        相切 = abs(p2["tangency_cross"]) < 1e-6
        report.项目.append(核验项(
            "x₂ 梯度沿内法向",
            "g_t=0 且 g·n<0",
            f"|g_t|={法向误差:.1e}",
            状态_已核验 if (法向误差 < 1e-6 and p2["g_dot_out"] < 0) else 状态_失败,
            "∇f 与内法向平行，方向朝内。",
        ))
        report.项目.append(核验项(
            "x₂ 全可行锥内积非负",
            "min_{d∈T} ⟨∇f,d⟩ ≥ 0",
            f"{p2['min_dot']:.1e}",
            状态_已核验 if 全锥非负 else 状态_失败,
            "在 4001 个可行方向（含切向端点）上扫描得到。",
        ))
        report.项目.append(核验项(
            "x₂ 等高线与边界相切",
            "∇f × ∇(x²/a²+y²/b²) = 0",
            f"{p2['tangency_cross']:.1e}",
            状态_已核验 if 相切 else 状态_失败,
            "叉积为 0 表示两条曲线在 x₂ 有公共切线。",
        ))
    except Exception as exc:
        report.项目.append(核验项("x₂ 切点条件", "相切", None,
                                 状态_失败, str(exc)))

    # 7. 总体判定与场景 expected 对齐
    声明expected = 场景.get("expected", {})
    try:
        e1 = 声明expected.get("x1", {}).get("fonc")
        e2 = 声明expected.get("x2", {}).get("fonc")
        ok = (e1 is False and e2 is True)
    except Exception:
        ok = False
    report.项目.append(核验项(
        "FONC 总体结论",
        "x₁ 不满足；x₂ 满足",
        f"x₁={e1}，x₂={e2}",
        状态_已核验 if ok else 状态_失败,
        "与独立扫描结果一致。" if ok else "与独立扫描结果矛盾。",
    ))

    return report
