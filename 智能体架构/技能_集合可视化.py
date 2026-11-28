"""通用集合可视化技能。

它不是“一个例题一个模板”，而是：
自然语言/集合表达式 → 集合解析器 → 通用 Scene JSON → 自动选图 → 独立核验。
"""
from __future__ import annotations

import re
from typing import Any

import 集合运算
from 配置 import 主题映射, 默认主题
from 核验_集合 import 核验 as 核验集合
from 渲染_集合 import render_set_html

技能信息 = {
    "编号": "集合可视化",
    "名称": "通用集合题可视化",
    "关键词": ["集合", "并集", "交集", "补集", "差集", "对称差", "子集",
             "真子集", "幂集", "笛卡尔积", "直积", "维恩图", "关系",
             "全集", "集合运算", "cardinality", "A∩B", "A∪B"],
    "参数": {
        "表达式": "集合定义 + 集合表达式/文字描述",
        "theme": "light | dark",
    },
    "核验项": ["集合基数", "结果一致性", "幂集大小", "笛卡尔积", "关系对"],
    "限制": "支持有限集合、集合运算、幂集、笛卡尔积、关系、2/3 集合维恩图；"
            "区间/无限集合和任意自然语言语义不在本版范围。",
}


def 匹配(请求: str) -> float:
    text = 请求.lower()
    hits = sum(1 for k in 技能信息["关键词"] if k.lower() in text)
    has_braces = "{" in 请求 and "}" in 请求 and "=" in 请求
    has_expr = bool(re.search(r"[A-Za-z]\s*[∪∩−△×]", 请求)) or "P(" in 请求
    if hits:
        return min(1.0, 0.45 + hits * 0.2)
    if has_braces or has_expr:
        return 0.55
    return 0.0


def 抽取参数(请求: str) -> dict[str, Any]:
    theme = 默认主题
    for word, value in 主题映射.items():
        if word in 请求:
            theme = value
            break
    try:
        parsed = 集合运算.解析请求(请求)
    except 集合运算.集合解析错误:
        raise
    parsed["theme"] = theme
    return parsed


def 构建场景(参数: dict[str, Any]) -> dict[str, Any]:
    p = dict(参数)
    theme = p.pop("theme", 默认主题)
    expression = p.get("expression", "")
    slug = p.get("output_slug") or "集合图"
    slug = re.sub(r"[\\/:*?\"<>|]", "_", slug)
    return {
        "schema_version": "1.0",
        "type": "set_theory_visualization",
        "title": f"集合可视化：{expression}",
        "subtitle": "输入任意有限集合题，自动解析运算并选择图形；结果由独立核验器复算。",
        "autoplay": False,
        "expression": expression,
        "operation": p.get("operation", "summary"),
        "sets": p.get("sets", []),
        "universe": p.get("universe", []),
        "result": p.get("result", []),
        "result_display": p.get("result_display", ""),
        "result_type": p.get("result_type", "set"),
        "diagram": p.get("diagram", "elements"),
        "relation": p.get("relation", []),
        "from_set": p.get("from_set", ""),
        "to_set": p.get("to_set", ""),
        "base_set": p.get("base_set", ""),
        "checks": p.get("checks", []),
        "steps": p.get("steps", []),
        "theme": theme,
        "notes": "集合图由通用集合解析器和渲染器生成；不是为每个例题单独写的页面。",
        "输出名": f"{slug}.html",
        "场景名": f"{slug}.json",
    }


def 核验(场景: dict[str, Any]):
    return 核验集合(场景)


def 渲染(场景: dict[str, Any], 档位: str = "简略") -> str:
    return render_set_html(场景)


def 修复(请求: str, 参数: dict[str, Any], 错误: list[str]) -> dict[str, Any]:
    # 集合解析失败通常不是“参数微调”能修的，直接明确失败。
    raise 集合运算.集合解析错误("集合题解析失败：" + "；".join(错误[:3]))
