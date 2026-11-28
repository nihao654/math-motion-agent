"""技能注册表与路由。

路由只负责“选哪个技能”，不负责编造答案。
没有技能匹配时明确拒绝，不把请求硬塞进一个模板。
"""
from __future__ import annotations

from typing import Any

import 技能_集合可视化
import 技能_最优化FONC
import 技能_水平集
import 技能_最速下降
import 技能_牛顿法
import 技能_黎曼几何
import 技能_线性变换
import 技能_拓扑曲面
import 技能_微分几何


class 不支持请求(ValueError):
    pass


技能列表 = [
    技能_牛顿法,
    技能_最速下降,
    技能_水平集,
    技能_最优化FONC,
    技能_黎曼几何,
    技能_集合可视化,
    技能_微分几何,
    技能_拓扑曲面,
    技能_线性变换,
]


def 路由(请求: str) -> Any:
    text = (请求 or "").strip()
    if not text:
        raise 不支持请求("请求为空。")

    打分 = [(技能.匹配(text), 技能) for 技能 in 技能列表]
    打分.sort(key=lambda item: item[0], reverse=True)
    最佳分数, 最佳技能 = 打分[0]
    if 最佳分数 <= 0:
        支持 = "、".join(f"{s.技能信息['编号']}（{s.技能信息['名称']}）" for s in 技能列表)
        raise 不支持请求(
            "没有匹配到已实现的技能。当前支持：" + 支持 +
            "。你可以换成这些类型的请求，或明确说明要画的是什么。"
        )
    return 最佳技能


def 支持列表() -> list[dict[str, Any]]:
    return [
        {
            "编号": s.技能信息["编号"],
            "名称": s.技能信息["名称"],
            "关键词": s.技能信息["关键词"],
            "限制": s.技能信息["限制"],
        }
        for s in 技能列表
    ]
