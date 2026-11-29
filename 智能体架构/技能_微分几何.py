"""技能：螺旋面 ↔ 悬链面的等距变形与极小曲面。"""
from __future__ import annotations

from typing import Any

from 配置 import 主题映射, 默认主题
from 核验_微分几何 import 第一基本形式, 曲线长度, 核验 as 核验微分几何
from 渲染_微分几何 import render_diffgeom_html

技能信息 = {
    "编号": "微分几何",
    "名称": "螺旋面 ↔ 悬链面：等距变形",
    "关键词": ["微分几何", "螺旋面", "悬链面", "等距", "极小曲面",
             "第一基本形式", "平均曲率", "H=0", "证明"],
    "参数": {
        "theme": "dark | light",
        "sample_u": "取样点 u，默认 0.6",
        "sample_v": "取样点 v，默认 0.8",
    },
    "核验项": ["E=G=cosh²v", "F=0", "H≈0", "曲线长度不变", "证明步骤"],
    "限制": "只覆盖这一个经典等距族；证明步骤是模板化的推导，不自动证明任意微分几何命题。",
}

取样点 = {"u": 0.6, "v": 0.8}
曲线V = 0.7
曲线U最小, 曲线U最大 = -2.8, 2.8
定义域 = {"uMin": -3.141592653589793, "uMax": 3.141592653589793,
        "vMin": -1.2, "vMax": 1.2, "uSegments": 96, "vSegments": 24}

证明步骤 = [
    {
        "title": "构造单参数曲面族",
        "t": 0.0,
        "body": "X(u,v,t) = (cos t·sinh v·sin u + sin t·cosh v·cos u, "
                "−cos t·sinh v·cos u + sin t·cosh v·sin u, u cos t + v sin t)。"
                "t=0 是螺旋面，t=π/2 是悬链面。",
    },
    {
        "title": "求切向量",
        "t": 0.25,
        "body": "计算 X_u 与 X_v；它们张成曲面在 p 点的切平面。图中在取样点画出两条切向量。",
    },
    {
        "title": "算第一基本形式",
        "t": 0.5,
        "body": "E = X_u·X_u = cosh²v，F = X_u·X_v = 0，G = X_v·X_v = cosh²v。三者都与 t 无关。",
    },
    {
        "title": "得到等距",
        "t": 0.75,
        "body": "ds² = E du² + 2F du dv + G dv² = cosh²v(du²+dv²)，与 t 无关，"
                "所以变形保持长度与角度。红色曲线 L(t) 应保持不变。",
    },
    {
        "title": "验证极小曲面",
        "t": 1.0,
        "body": "平均曲率 H = (E·N − 2F·M + G·L)/(2(EG−F²)) = 0；"
                "t=0 的螺旋面与 t=π/2 的悬链面都是极小曲面。",
    },
]


def 匹配(请求: str) -> float:
    text = 请求.lower()
    hits = sum(1 for k in 技能信息["关键词"] if k.lower() in text)
    return min(1.0, hits / 2) if hits else 0.0


def 抽取参数(请求: str) -> dict[str, Any]:
    theme = 默认主题
    for word, value in 主题映射.items():
        if word in 请求:
            theme = value
            break
    return {"theme": theme, "sample_u": 取样点["u"], "sample_v": 取样点["v"]}


def 构建场景(参数: dict[str, Any]) -> dict[str, Any]:
    u = float(参数.get("sample_u", 取样点["u"]))
    v = float(参数.get("sample_v", 取样点["v"]))
    f = 第一基本形式(u, v, 0.0)
    l0 = 曲线长度(0.0, 曲线V, 曲线U最小, 曲线U最大)
    return {
        "schema_version": "1.0",
        "type": "differential_geometry_isometric_family",
        "title": "螺旋面 ↔ 悬链面：等距变形与极小曲面",
        "subtitle": "经典微分几何题：第一基本形式 E=G=cosh²v、F=0 与 t 无关，H=0。"
                    " 拖动 t 看曲面变形，右侧证明步骤会跟着推进。",
        "problem": "证明螺旋面与悬链面之间存在等距变形，并说明两者都是极小曲面。",
        "autoplay": True,
        "family": 定义域,
        "samplePoint": {"u": u, "v": v},
        "curveV": 曲线V,
        "curveUMin": 曲线U最小,
        "curveUMax": 曲线U最大,
        "steps": 证明步骤,
        "colors": {"helicoid": "#59e3ff", "catenoid": "#8fc7ff"},
        "light_colors": {"helicoid": "#8fd0df", "catenoid": "#9aa9c4"},
        "theme": 参数.get("theme", 默认主题),
        "expected": {
            "E": f["E"], "F": f["F"], "G": f["G"],
            "H": 0.0, "curveLength0": l0,
        },
        "notes": "这是 Bonnet 的经典等距族；数值面板用有限差分复算，"
                 "动画用于几何直觉，完整推导见右侧步骤。",
    }


def 核验(场景: dict[str, Any]):
    return 核验微分几何(场景)


def 渲染(场景: dict[str, Any], 档位: str = "简略") -> str:
    return render_diffgeom_html(场景)


def 修复(请求: str, 参数: dict[str, Any], 错误: list[str]) -> dict[str, Any]:
    return {"theme": 默认主题, "sample_u": 取样点["u"], "sample_v": 取样点["v"],
            "警告": "微分几何参数无效，已回退到默认取样点：" + "；".join(错误[:3])}
