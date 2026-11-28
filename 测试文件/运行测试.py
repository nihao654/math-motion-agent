"""运行回归测试。

用法：
    py 运行测试.py          # 全量
    py 运行测试.py --快     # 只跑通用引擎相关模块
    py 运行测试.py --只 测试_通用二维
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

测试目录 = Path(__file__).resolve().parent
项目根目录 = 测试目录.parent
架构目录 = 项目根目录 / "智能体架构"
sys.path.insert(0, str(测试目录))
sys.path.insert(0, str(架构目录))

全部模块 = [
    "测试_牛顿法",
    "测试_最速下降",
    "测试_水平集",
    "测试_最优化FONC",
    "测试_黎曼几何",
    "测试_集合可视化",
    "测试_线性变换",
    "测试_拓扑曲面",
    "测试_微分几何",
    "测试_智能体闭环",
    "测试_通用二维",
    "测试_通用三维",
    "测试_档位与缓存",
    "测试_过程控件",
    "测试_查文件",
    "测试_导数切线",
    "测试_特征向量",
    "测试_向量场",
    "测试_保角映射",
    "测试_中心极限",
    "测试_群作用对照",
]
快测模块 = ["测试_通用二维", "测试_通用三维", "测试_查文件"]

参数 = sys.argv[1:]
模式 = "全量"
模块列表 = list(全部模块)
if "--只" in 参数:
    i = 参数.index("--只")
    if i + 1 >= len(参数):
        print("缺少 --只 的模块名")
        raise SystemExit(2)
    模块名 = 参数[i + 1]
    if 模块名 not in 全部模块:
        print(f"未知模块：{模块名}")
        print("可选：" + "、".join(全部模块))
        raise SystemExit(2)
    模块列表 = [模块名]
    模式 = f"只跑 {模块名}"
elif "--快" in 参数:
    模块列表 = list(快测模块)
    模式 = "快测"

加载器 = unittest.TestLoader()
套件 = unittest.TestSuite()
for 模块名 in 模块列表:
    套件.addTests(加载器.loadTestsFromName(模块名))

结果 = unittest.TextTestRunner(verbosity=2).run(套件)
print()
if 模式 == "快测":
    print(f"共运行 {结果.testsRun} 个测试（快测模式，未覆盖核验与技能）；"
          f"失败 {len(结果.failures)} 个，错误 {len(结果.errors)} 个。")
elif 模式.startswith("只跑"):
    print(f"共运行 {结果.testsRun} 个测试（{模式}）；"
          f"失败 {len(结果.failures)} 个，错误 {len(结果.errors)} 个。")
else:
    print(f"共运行 {结果.testsRun} 个测试；失败 {len(结果.failures)} 个，错误 {len(结果.errors)} 个。")
raise SystemExit(0 if 结果.wasSuccessful() else 1)
