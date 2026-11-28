"""用「看见变换智能体」生成 应用/ 文件夹里的 FONC 动态演示。

流程与主循环完全一致：
路由 → 抽取参数 → 构建 Scene → 协议校验 → 独立核验 → 本地渲染 → 写 HTML/JSON/运行记录。

用法：
    py 生成应用.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from 智能体主循环 import 看见变换智能体
from 模型客户端 import 获取模型

根目录 = Path(__file__).resolve().parent.parent

请求 = (
    "请用最优化一阶必要条件 FONC 解释图 6-2：椭圆可行域 Ω 的边界上有两个点 x1、x2，"
    "x1 存在可行方向 d1 使内积小于 0，x2 的梯度指向可行集内。"
    "请画出等高线、梯度、可行方向锥与夹角，生成可拖拽、可扫描可行方向的动态 HTML，"
    "用暗色背景。"
)


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    模型 = 获取模型()
    agent = 看见变换智能体(模型=模型, 输出目录=根目录 / "展示素材" / "应用")
    result = agent.运行(请求)

    print("=" * 72)
    print(f"请求：{result.请求}")
    print(f"技能：{result.技能名}（{result.技能编号}）")
    print(f"核验：{result.核验.总体状态}")
    for item in result.核验.项目:
        print(f"  [{item.状态}] {item.名称}：{item.值}")
    if result.网页路径:
        print(f"HTML：{result.网页路径}")
        print(f"场景：{result.场景路径}")
        print(f"记录：{result.记录路径}")
    else:
        print("未生成正式 HTML。")
    if result.警告:
        print("警告：")
        for warning in result.警告:
            print(f"  - {warning}")
    return 0 if result.网页路径 else 1


if __name__ == "__main__":
    raise SystemExit(main())
