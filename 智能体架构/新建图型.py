"""生成新图型的适配函数骨架（不自动改注册表）。

用法：
    py 智能体架构\\新建图型.py 双曲抛物面 --维度 二维
    py 智能体架构\\新建图型.py 螺旋面 --维度 三维
"""
from __future__ import annotations

import sys
from pathlib import Path

from 查文件 import _注册行号

架构目录 = Path(__file__).resolve().parent

_二维模板 = '''"""适配_{名称}：把场景压成二维视图模型（脚手架生成，≤60 行）。"""
from __future__ import annotations

from typing import Any

from 视图模型 import 空视图模型, 校验视图模型
from 适配_二维 import _统一范围


def 适配_{名称}(scene: dict) -> dict:
    """把 {名称} 场景压成视图模型。

    必填输出：vm["坐标"]、vm["图元"]；可选：vm["过程"]、vm["面板"]、vm["说明"]。
    """
    vm = 空视图模型(scene.get("title", "{名称}"))
    # TODO 1. 从 scene 读参数
    # TODO 2. 计算几何点
    vm["坐标"] = _统一范围([-3, 3], [-3, 3], True)
    # TODO 3. vm["图元"].append({{...}})
    # 可选：vm["过程"] = {{"总步数": 100, "标签": "t=0", "末标签": "t=2π", "模式": "连续"}}
    return vm


if __name__ == "__main__":
    vm = 适配_{名称}({{"title": "{名称}"}})
    errors = 校验视图模型(vm)
    if errors:
        print("视图模型校验失败：", errors)
        raise SystemExit(1)
    print("视图模型校验通过")
'''

_三维模板 = '''"""适配_{名称}：把场景压成三维视图模型（脚手架生成，≤60 行）。"""
from __future__ import annotations

from typing import Any

from 适配_三维 import _骨架
from 视图模型 import 校验三维视图模型


def 适配_{名称}(scene: dict) -> dict:
    """把 {名称} 场景压成三维视图模型。

    必填输出：vm["图元"]；可选：vm["过程"]、vm["面板"]、vm["说明"]。
    """
    vm = _骨架(scene.get("title", "{名称}"))
    # TODO 1. 从 scene 读参数
    # TODO 2. 用预设曲面/网格生成几何
    # TODO 3. vm["图元"].append({{"类型": "三角面片", ...}})
    # 可选：vm["过程"] = {{"总步数": 100, "标签": "t=0", "末标签": "t=1", "模式": "连续"}}
    return vm


if __name__ == "__main__":
    vm = 适配_{名称}({{"title": "{名称}"}})
    errors = 校验三维视图模型(vm)
    if errors:
        print("三维视图模型校验失败：", errors)
        raise SystemExit(1)
    print("视图模型校验通过")
'''


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not argv:
        print("用法：py 新建图型.py 名称 --维度 二维|三维")
        return 2
    名称 = next((a for a in argv if not a.startswith("--") and a not in {"二维", "三维"}), "")
    if not 名称:
        print("缺少图型名称")
        return 2
    if any(ch in 名称 for ch in '\\/:*?"<>|'):
        print("名称不能包含路径字符")
        return 2
    维度 = "三维" if "三维" in argv or "3D" in argv or "3" in argv else "二维"
    模板 = _三维模板 if 维度 == "三维" else _二维模板
    文件 = 架构目录 / f"适配_{名称}.py"
    if 文件.exists():
        print(f"文件已存在，不覆盖：{文件}")
        return 1
    文件.write_text(模板.format(名称=名称), encoding="utf-8")
    行号 = _注册行号()
    引擎 = "渲染_通用三维.渲染三维" if 维度 == "三维" else "渲染_通用二维.渲染视图"
    print(f"已生成：{文件}（{len(文件.read_text(encoding='utf-8').splitlines())} 行）")
    print()
    print("需要手工完成的三步：")
    print(f"1. 在 智能体架构/图型注册表.py 第 {行号} 行（图型表 内）追加：")
    print(f'''    "{名称}": {{
        "名称": "{名称}",
        "场景类型": ["new_type"],
        "维度": {3 if 维度 == "三维" else 2},
        "适配器": "适配_{名称}.适配_{名称}",
        "引擎": "{引擎}",
        "说明": "…",
    }},''')
    print(f"2. 在 测试文件/ 新建 测试_{名称}.py，覆盖适配、场景协议和渲染。")
    print("3. 运行验证：")
    print(f"   py 智能体架构\\适配_{名称}.py")
    print("   py 测试文件\\运行测试.py --快")
    print()
    print("注意：本脚本没有自动修改 图型注册表.py。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
