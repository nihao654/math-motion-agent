"""看见变换智能体 · 命令行入口。

用法：
    python 运行智能体.py
    python 运行智能体.py "请画出 Möbius 带，用亮色背景"
    python 运行智能体.py --请求 "证明螺旋面与悬链面等距"

不传参数时，会读取 示例请求.json，依次运行 12 张精选图型示例，生成 输出/ 下的 HTML。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from 智能体主循环 import 看见变换智能体
from 模型客户端 import 获取模型

根目录 = Path(__file__).resolve().parent
示例文件 = 根目录 / "示例请求.json"


def _读取示例() -> list[str]:
    if 示例文件.exists():
        data = json.loads(示例文件.read_text(encoding="utf-8"))
        return [item["请求"] for item in data]
    return [
        "把矩阵 [[1.4,0.8],[0.2,1.1]] 画出来，并显示行列式和特征方向。",
        "画出 Möbius 带，解释为什么它只有一个面；用暗色背景。",
        "请证明螺旋面与悬链面等距，并说明两者都是极小曲面；用亮色背景。",
    ]


def _打印结果(result) -> None:
    print("=" * 72)
    print(f"请求：{result.请求}")
    print(f"技能：{result.技能名}（{result.技能编号}）")
    print(f"核验：{result.核验.总体状态}")
    for item in result.核验.项目:
        print(f"  [{item.状态}] {item.名称}：{item.值}")
    if result.网页路径:
        print(f"HTML：{result.网页路径}")
        print(f"场景：{result.场景路径}")
    else:
        print("未生成正式 HTML。")
    if result.警告:
        print("警告：")
        for warning in result.警告:
            print(f"  - {warning}")
    print(f"轨迹事件：{len(result.轨迹)} 条")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    args = [a for a in sys.argv[1:] if a != "--请求"]
    请求列表 = [a for a in args if a] or _读取示例()
    模型 = 获取模型()
    print(f"模型：{模型.名称}（{'真实接口' if 模型.是否真实 else '模拟/规则模式'}）")

    agent = 看见变换智能体(模型=模型)
    for 请求 in 请求列表:
        try:
            result = agent.运行(请求)
        except Exception as exc:
            print("=" * 72)
            print(f"请求失败：{请求}")
            print(f"原因：{exc}")
            continue
        _打印结果(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
