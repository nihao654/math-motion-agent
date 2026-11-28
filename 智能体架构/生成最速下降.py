"""用「看见变换智能体」生成 应用/ 文件夹里的最速下降锯齿路径演示。"""
from __future__ import annotations

import sys
from pathlib import Path

from 智能体主循环 import 看见变换智能体
from 模型客户端 import 获取模型

根目录 = Path(__file__).resolve().parent.parent

请求 = (
    "请画最速下降法在等高线上的锯齿路径：抛物曲面 z=f(x,y) 的等高线，"
    "从 x0 沿 -∇f(x0) 出发，用精确线搜索落到下一条等高线；说明相邻两段垂直、"
    "每一段从法向出发在切点到达，形成锯齿。用暗色背景，κ=3，x0=(1.8,1.2)，2 步。"
)


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    agent = 看见变换智能体(模型=获取模型(), 输出目录=根目录 / "展示素材" / "应用")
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
