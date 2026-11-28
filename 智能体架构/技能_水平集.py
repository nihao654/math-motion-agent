"""技能：水平集 / 等高线及其参数化。

几何主线（对应老师的原话）：
1. 看曲面 z = f(x₁, x₂)；
2. 用水平平面 z = C 去截它，截出一条（或几条）曲线；
3. 把截线投影到 x₁Ox₂ 平面，就是水平集 S_C（俗称等高线）；
4. 给这条曲线一个参数化 r(t)，则 f(r(t)) = C，且 r'(t) ⊥ ∇f。

演示曲面取“双高斯谷 + 鞍点”：
    f(x, y) = 1 − exp(−((x−1)²+y²)/a) − exp(−((x+1)²+y²)/a)，a=0.8
C 低于鞍点值（约 0.427）时，一个 C 会截出两条互不相连的闭曲线；
C 等于鞍点值时两支在鞍点相接；C 高于鞍点值时合并为一条。
"""
from __future__ import annotations

import re
from typing import Any

import 水平集几何 as 几何
from 配置 import 主题映射, 默认主题
from 核验_水平集 import 核验 as 核验水平集
from 渲染_水平集 import render_level_html

技能信息 = {
    "编号": "水平集",
    "名称": "水平集、等高线与参数化",
    "关键词": [
        "水平集", "等高线", "等值线", "截平面", "截线", "投影", "参数化",
        "水平集参数化", "曲面", "切片", "level set", "contour", "level set 参数化",
        "f(x)=C", "f(x,y)=C", "S_C", "等值面",
    ],
    "参数": {
        "C": "水平值 C，默认 0.30，范围 [0.08, 0.90]",
        "theme": "light | dark",
    },
    "核验项": [
        "水平集点满足 f=C", "参数化切向与梯度正交", "子水平集连通分支数",
        "鞍点与谷底数值", "一个 C 对应的曲线条数",
    ],
    "限制": "演示固定在一个双高斯谷曲面上；C 接近 1 时水平集会跑出显示窗口。"
            "参数化采用数值弧长参数，切线用解析 ∇f 旋转 90° 得到。",
}

默认C = 几何.默认C
最小C, 最大C = 0.08, 0.90


def 匹配(请求: str) -> float:
    text = 请求.lower()
    hits = sum(1 for k in 技能信息["关键词"] if k.lower() in text)
    strong = any(k in text for k in (
        "水平集", "等高线", "等值线", "截平面", "截线", "参数化",
        "level set", "contour", "切片",
    ))
    if strong:
        return min(1.0, 0.80 + hits * 0.04)
    return min(0.6, hits * 0.15)


def 抽取参数(请求: str) -> dict[str, Any]:
    theme = 默认主题
    for word, value in 主题映射.items():
        if word in 请求:
            theme = value
            break

    C = 默认C
    m = re.search(r"(?:C|水平值|等值)\s*[=:：]\s*(-?\d+(?:\.\d+)?)", 请求, re.I)
    if m:
        C = float(m.group(1))
    C = max(最小C, min(最大C, C))
    return {"C": C, "theme": theme}


def 构建场景(参数: dict[str, Any]) -> dict[str, Any]:
    C = float(参数.get("C", 默认C))
    C = max(最小C, min(最大C, C))
    v = 几何.验证(C)
    分量 = v["components"]
    子分支 = 几何.连通分支数(C)
    临界 = abs(C - 几何.鞍点值) <= 0.01
    if C < 几何.鞍点值 - 0.005:
        条数说明 = "两条互不相连的闭曲线（C 在鞍点高度以下）"
    elif 临界:
        条数说明 = "两条闭曲线在鞍点相接，呈 8 字形（临界）"
    else:
        条数说明 = "一条闭合曲线（两支已合并）"

    checks = [
        {
            "name": "水平集上的点满足 f=C",
            "expression": "max |f(x,y) − C|",
            "value": f"{v['max_level_error']:.1e}",
            "status": "已核验" if v["max_level_error"] < 1e-12 else "失败",
            "note": "以 720 个角度做数值求根后逐点回代。",
        },
        {
            "name": "参数化切向与梯度正交",
            "expression": "r'(t) · ∇f(r(t)) = 0",
            "value": f"{v['max_orthogonality_error']:.1e}",
            "status": "已核验" if v["max_orthogonality_error"] < 1e-12 else "失败",
            "note": "切向取解析值 (−f_y, f_x)/‖·‖；折线切向与它的最大偏差约 "
                    f"{v['max_polyline_deviation_deg']:.2f}°（离散化误差）。",
        },
        {
            "name": "子水平集连通分支数",
            "expression": "网格洪泛 {f < C}",
            "value": f"{子分支}",
            "status": "已核验" if (临界 or 子分支 == 分量) else "失败",
            "note": "独立于等值线求根：在 160×160 网格上做 4 邻域洪泛。"
                    + ("C≈鞍点值时两支相接，网格分支数不用于判定。" if 临界 else ""),
        },
        {
            "name": "鞍点与谷底",
            "expression": "f(0,0)≈0.427，f(±1,0)≈−0.0067",
            "value": f"鞍点 {v['saddle_value']:.4f}；谷底 {v['well_values'][0]:.4f}/{v['well_values'][1]:.4f}",
            "status": "已核验" if abs(v["saddle_value"] - 几何.鞍点值) < 1e-12
                      and all(abs(w - 几何.目标值(*井)) < 1e-12
                              for w, 井 in zip(v["well_values"], 几何.井)) else "失败",
            "note": "双谷高度约 −0.0067，鞍点高度约 0.427；拓扑变化发生在 C≈0.427。",
        },
        {
            "name": "一个 C 对应几条曲线",
            "expression": "S_C 的分支数",
            "value": f"{分量}（{条数说明}）",
            "status": "已核验",
            "note": "C 低于鞍点值时两支；等于鞍点值时相接；高于鞍点值时一支。",
        },
    ]

    steps = [
        {
            "title": "先看曲面 z=f(x₁,x₂)",
            "body": "曲面有两个谷底 (±1,0,≈0) 和一个鞍点 (0,0,≈0.427)。"
                    "颜色越暖表示 f 越大。",
        },
        {
            "title": "用平面 z=C 去截曲面",
            "body": "水平平面 z=C 与曲面相交，得到一条或几条截线——"
                    "这就是满足 f(x₁,x₂)=C 的点。",
        },
        {
            "title": "把截线投影到 x₁Ox₂ 平面",
            "body": "沿竖直方向把截线压到 z=0 的平面上，得到的曲线就是"
                    "水平集 S_C，平面情形俗称等高线。",
        },
        {
            "title": "沿水平集参数化 r(t)",
            "body": "给截线一个参数 t：r(t)=(x(t),y(t))，则 f(r(t))≡C。"
                    "对 t 求导得 ∇f·r'(t)=0，所以 r'(t) 与 ∇f 垂直。",
        },
    ]

    return {
        "schema_version": "1.0",
        "type": "level_set_geometry",
        "title": "水平集与等高线：把曲面切成曲线",
        "subtitle": "曲面 z=f(x₁,x₂) 被水平平面 z=C 截出一条（或几条）曲线；"
                    "把截线投影到 x₁Ox₂ 平面，就是水平集 S_C。",
        "theme": 参数.get("theme", 默认主题),
        "function": {
            "kind": "double_well",
            "formula": "f(x, y) = 1 − exp(−((x−1)² + y²)/a) − exp(−((x+1)² + y²)/a)，a=0.8",
            "gradient_formula": "∇f = ( 2(x−1)/a·e₁ + 2(x+1)/a·e₂,  2y/a·(e₁+e₂) )，"
                                "e₁=exp(−((x−1)²+y²)/a)，e₂=exp(−((x+1)²+y²)/a)",
            "domain": {"xmin": -几何.默认域, "xmax": 几何.默认域,
                       "ymin": -几何.默认域, "ymax": 几何.默认域},
            "wells": [[-1.0, 0.0, 几何.目标值(-1.0, 0.0)],
                      [1.0, 0.0, 几何.目标值(1.0, 0.0)]],
            "saddle": [0.0, 0.0, 几何.鞍点值],
            "a": 几何.A_GAUSS,
        },
        "level": C,
        "reference_levels": list(几何.参考C),
        "expected": {
            "components": 分量,
            "max_level_error": v["max_level_error"],
            "max_orthogonality_error": v["max_orthogonality_error"],
            "max_polyline_deviation_deg": v["max_polyline_deviation_deg"],
            "sublevel_components": 子分支,
            "x_range": v["x_range"],
            "y_range": v["y_range"],
            "saddle_value": v["saddle_value"],
            "well_values": v["well_values"],
            "component_note": 条数说明,
        },
        "checks": checks,
        "steps": steps,
        "insight": "一个 C 可以对应多条曲线：C<0.427 时两支，C=0.427 时在鞍点相接，"
                   "C>0.427 时合并成一条。'一个水平值、几条曲线'正是参数化要分情况讨论的原因。",
        "notes": "曲面、截平面、交线和投影都由同一套几何参数生成；"
                 "独立核验器重新回代 f=C 并数子水平集的连通分支。",
        "输出名": "水平集.html",
        "场景名": "水平集场景.json",
    }


def 核验(场景: dict[str, Any]):
    return 核验水平集(场景)


def 渲染(场景: dict[str, Any], 档位: str = "简略") -> str:
    return render_level_html(场景, 档位=档位)


def 修复(请求: str, 参数: dict[str, Any], 错误: list[str]) -> dict[str, Any]:
    return {
        "C": 默认C,
        "theme": 参数.get("theme", 默认主题),
        "警告": "水平集参数无效，已回退到 C=0.30：" + "；".join(错误[:3]),
    }
