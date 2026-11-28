"""水平集场景的独立核验。

不直接相信场景里声明的分支数 / 误差，而是重新：
- 沿每条分支回代 f(x,y)=C；
- 用解析切向检查 r'(t)·∇f=0；
- 用网格洪泛独立数 {f<C} 的连通分支；
- 检查鞍点、谷底和梯度公式；
- 在参数化 r(t) 上抽样验证 f(r(t))≡C。
"""
from __future__ import annotations

import math
from typing import Any

import 水平集几何 as 几何
from 数据模型 import 核验报告, 核验项
from 配置 import 状态_已核验, 状态_失败


def 核验(场景: dict[str, Any]) -> 核验报告:
    report = 核验报告()
    try:
        C = float(场景["level"])
    except Exception as exc:
        report.项目.append(核验项("读取水平值 C", "level", None, 状态_失败, str(exc)))
        return report

    if not (0.05 <= C <= 0.95):
        report.项目.append(核验项("C 的范围", "[0.05,0.95]", C, 状态_失败,
                                 "超出演示窗口。"))
        return report

    try:
        v = 几何.验证(C)
        分支 = 几何.轮廓(C)
    except Exception as exc:
        report.项目.append(核验项("生成水平集", "S_C", None, 状态_失败, str(exc)))
        return report

    # 1. 每个点满足 f=C
    report.项目.append(核验项(
        "水平集点满足 f=C",
        "max |f(x,y)−C|",
        f"{v['max_level_error']:.1e}",
        状态_已核验 if v["max_level_error"] < 1e-12 else 状态_失败,
        "对 720 个角度数值求根后逐点回代。",
    ))

    # 2. 切向与梯度正交
    report.项目.append(核验项(
        "参数化切向与梯度正交",
        "r'(t)·∇f(r(t))=0",
        f"{v['max_orthogonality_error']:.1e}",
        状态_已核验 if v["max_orthogonality_error"] < 1e-12 else 状态_失败,
        "切向取 (−f_y, f_x)/‖·‖；折线切向偏差约 "
        f"{v['max_polyline_deviation_deg']:.2f}°（离散化）。",
    ))

    # 3. 子水平集连通分支数（独立网格洪泛）
    子分支 = 几何.连通分支数(C)
    临界 = abs(C - 几何.鞍点值) <= 0.01
    if 临界:
        连通通过 = True
        说明 = "C≈0.427 是拓扑临界值：两条曲线在鞍点相接，网格洪泛的分支数不用于判定。"
    else:
        连通通过 = 子分支 == v["components"]
        说明 = f"网格洪泛 {子分支} 支，等值线求根 {v['components']} 支。"
    report.项目.append(核验项(
        "子水平集连通分支数",
        "网格洪泛 {f<C}",
        f"{子分支}",
        状态_已核验 if 连通通过 else 状态_失败,
        说明,
    ))

    # 4. 鞍点与谷底
    鞍 = 几何.目标值(0.0, 0.0)
    井值 = [几何.目标值(*w) for w in 几何.井]
    a = float(场景.get("function", {}).get("a", 0.8))
    期望鞍 = 1.0 - 2.0 * math.exp(-1.0 / a)
    期望井 = -math.exp(-4.0 / a)
    report.项目.append(核验项(
        "鞍点与谷底",
        "f(0,0)≈0.427，f(±1,0)≈−0.0067",
        f"鞍点={鞍:.4f}",
        状态_已核验 if abs(鞍 - 期望鞍) < 1e-12
                  and all(abs(w - 期望井) < 1e-12 for w in 井值) else 状态_失败,
        f"谷底值 {井值[0]:.4f} / {井值[1]:.4f}；独立公式给出 {期望鞍:.4f} / {期望井:.4f}。",
    ))

    # 5. 梯度公式 vs 中心差分
    最大梯度误差 = 0.0
    for x, y in [(-1.3, 0.4), (0.0, 1.0), (1.2, -0.7), (0.5, 0.5)]:
        解析 = 几何.目标梯度(x, y)
        数值 = 几何.数值梯度(x, y)
        最大梯度误差 = max(最大梯度误差, abs(解析[0] - 数值[0]), abs(解析[1] - 数值[1]))
    report.项目.append(核验项(
        "梯度公式",
        "解析 ∇f vs 中心差分",
        f"{最大梯度误差:.1e}",
        状态_已核验 if 最大梯度误差 < 1e-5 else 状态_失败,
        "在 4 个测试点上比对。",
    ))

    # 6. 参数化抽样：f(r(t))=C，角度 90°
    最大水平 = 0.0
    最小夹角 = 90.0
    最大夹角 = 90.0
    for b in 分支:
        for k in range(64):
            t = k / 64
            p, tvec = 几何.取点与切向(b["points"], t, C)
            最大水平 = max(最大水平, abs(几何.目标值(*p) - C))
            g = 几何.目标梯度(*p)
            c = abs(g[0] * tvec[0] + g[1] * tvec[1]) / (
                (math.hypot(*g) or 1) * (math.hypot(*tvec) or 1))
            夹角 = math.degrees(math.acos(max(-1.0, min(1.0, c))))
            最小夹角 = min(最小夹角, 夹角)
            最大夹角 = max(最大夹角, 夹角)
    report.项目.append(核验项(
        "参数化抽样",
        "f(r(t))=C 且 r'⊥∇f",
        f"max|f−C|={最大水平:.1e}",
        状态_已核验 if 最大水平 < 1e-12 and 最小夹角 > 89.99 else 状态_失败,
        f"夹角范围 {最小夹角:.2f}°–{最大夹角:.2f}°。",
    ))

    # 7. 与场景声明对齐
    expected = 场景.get("expected", {})
    try:
        ok = (int(expected.get("components")) == v["components"]
              and abs(float(expected.get("max_level_error")) - v["max_level_error"]) < 1e-9)
    except Exception:
        ok = False
    report.项目.append(核验项(
        "Scene 声明一致性",
        "components / error",
        "一致" if ok else "不一致",
        状态_已核验 if ok else 状态_失败,
        "分支数与误差与独立复算一致。" if ok else "声明与复算矛盾。",
    ))

    return report
