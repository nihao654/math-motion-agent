"""用「看见变换智能体」生成 应用/ 文件夹里的牛顿法对比演示。"""
from __future__ import annotations

import sys
from pathlib import Path

from 智能体主循环 import 看见变换智能体
from 模型客户端 import 获取模型

根目录 = Path(__file__).resolve().parent.parent

请求 = (
    "请画教材 9.2 图 9-2 的牛顿法对比：二次型 f=1/2 x^T Q x，任意初始点牛顿法一步收敛到 x*；"
    "同一组椭圆等高线上，牛顿方向 -Q^{-1}g 一步直达 x*，负梯度 -g 垂直于等高线、不指向 x*，"
    "最速下降只能走锯齿；说明起点在 Q 特征方向时最速下降也一步。用暗色背景，κ=4，x0=(2.6,1.6)。"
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
