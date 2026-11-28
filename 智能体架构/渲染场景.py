"""只写场景 JSON 就能出图的命令行入口。

用法：
    py 智能体架构\\渲染场景.py 我的场景.json            # 默认精致
    py 智能体架构\\渲染场景.py 我的场景.json --简略     # 显式简略

它按 图型注册表 自动选择适配器与通用引擎；不需要新增任何渲染 py。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from 图型注册表 import 适配并渲染, 查找, 列出
from 场景协议 import 校验场景
from 配置 import 输出目录


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not argv:
        print("用法：py 渲染场景.py 场景.json [--精致]")
        print("当前支持的场景类型：")
        for 项 in 列出():
            print(f"  - {'、'.join(项['场景类型'])}（{项['维度']}D · {项['名称']}）")
        return 2

    if "--简略" in argv and "--精致" in argv:
        print("--简略 与 --精致 不能同时使用")
        return 2
    档位 = "简略" if "--简略" in argv else "精致"
    路径参数 = [a for a in argv if not a.startswith("--")]
    if not 路径参数:
        print("缺少场景 JSON 路径。")
        return 2
    路径 = Path(路径参数[0])
    scene = json.loads(路径.read_text(encoding="utf-8"))
    错误 = 校验场景(scene)
    if 错误:
        print("场景协议未通过：")
        for e in 错误:
            print("  -", e)
        return 1
    项 = 查找(scene.get("type", ""))
    if not 项:
        print(f"没有适配器覆盖场景类型：{scene.get('type')!r}")
        return 1
    html = 适配并渲染(scene, 档位=档位)
    if not html:
        print("适配器没有返回可渲染的视图模型。")
        return 1
    输出目录.mkdir(parents=True, exist_ok=True)
    输出 = 输出目录 / (项.get("输出名") or f"通用_{scene.get('type', '图形')}.html")
    输出.write_text(html, encoding="utf-8")
    print(f"已生成：{输出}")
    print(f"图型：{项['名称']}（{项['维度']}D） · 档位：{档位}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
