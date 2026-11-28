"""按类型查最小文件清单的测试。"""
from __future__ import annotations

import unittest
from pathlib import Path

from 技能文件索引 import 分类清单, 按任务, 按场景类型, 查
from 查文件 import 生成上下文


架构目录 = Path(__file__).resolve().parents[1] / "智能体架构"
根目录 = Path(__file__).resolve().parents[1]


class 测试_查文件(unittest.TestCase):
    def test_最速下降(self):
        信息 = 查("请画最速下降路径，kappa=3，x0=(1.8,1.2)，2 步")
        self.assertEqual(信息["类别"], "最优化")
        self.assertEqual(信息["技能"], "最速下降")
        self.assertIn("适配_二维.py", 信息["文件"])
        self.assertIn("渲染_最速下降.py", 信息["旧渲染器（默认不读）"])
        self.assertNotIn("渲染_最速下降.py", 信息["文件"])

    def test_集合(self):
        信息 = 查("A={1,2,3}, B={2,3,4}，求 A∩B")
        self.assertEqual(信息["类别"], "集合")
        self.assertIn("集合运算.py", 信息["文件"])

    def test_三维类型(self):
        信息 = 按场景类型("topology_surface_3d")
        self.assertIsNotNone(信息)
        self.assertEqual(信息["类别"], "拓扑曲面")
        self.assertIn("预设曲面.py", 信息["文件"])
        self.assertIn("渲染_通用三维.py", 信息["文件"])

    def test_未知类型(self):
        self.assertIsNone(按场景类型("不存在的类型"))

    def test_文件都存在(self):
        for 类型 in ("level_set_geometry", "set_theory_visualization",
                   "linear_transform_2d", "topology_surface_3d",
                   "differential_geometry_isometric_family", "riemannian_holonomy"):
            信息 = 按场景类型(类型)
            for f in 信息["文件"] + 信息["旧渲染器（默认不读）"]:
                self.assertTrue((架构目录 / f).exists(), f"{类型}: {f}")

    def test_分类md存在(self):
        for 项 in 分类清单():
            self.assertTrue((根目录 / 项["分类文件"]).exists(), 项["分类文件"])

    def test_按任务加图型(self):
        信息 = 按任务("最速下降", "加图型")
        self.assertEqual(信息["任务"], "加图型")
        self.assertIn("视图模型.py", 信息["文件"])
        self.assertIn("图型注册表.py", 信息["文件"])
        self.assertNotIn("渲染_公共.py", 信息["文件"])
        self.assertNotIn("核验_最速下降.py", 信息["文件"])
        self.assertNotIn("技能_最速下降.py", 信息["文件"])
        self.assertLess(sum((架构目录 / f).stat().st_size for f in 信息["文件"]), 40_000)

    def test_按任务调数学(self):
        信息 = 按任务("最速下降", "调数学")
        self.assertIn("技能_最速下降.py", 信息["文件"])
        self.assertIn("核验_最速下降.py", 信息["文件"])
        self.assertIn("最速下降几何.py", 信息["文件"])
        self.assertNotIn("渲染_公共.py", 信息["文件"])
        self.assertLess(sum((架构目录 / f).stat().st_size for f in 信息["文件"]), 40_000)

    def test_按任务改界面(self):
        信息 = 按任务("最速下降", "改界面")
        self.assertIn("渲染_公共.py", 信息["文件"])
        self.assertIn("渲染_通用二维.py", 信息["文件"])
        info3 = 按任务("拓扑曲面", "改界面")
        self.assertIn("渲染_通用三维.py", info3["文件"])

    def test_按任务非法(self):
        with self.assertRaises(ValueError):
            按任务("最速下降", "乱写")

    def test_上下文加图型(self):
        信息 = 按任务("最速下降", "加图型")
        包 = 生成上下文(信息, "加图型")
        self.assertLess(len(包.encode("utf-8")), 15_000)
        self.assertIn("def 适配_最速下降", 包)
        self.assertIn("## 2.", 包)
        self.assertIn("## 5.", 包)
        self.assertIn("## 6.", 包)
        self.assertNotIn("--bg:", 包)
        self.assertNotIn(".panel{", 包)

    def test_上下文三维(self):
        信息 = 按任务("拓扑曲面", "加图型")
        包 = 生成上下文(信息, "加图型")
        self.assertLess(len(包.encode("utf-8")), 15_000)
        self.assertIn("def 适配_拓扑曲面", 包)
        self.assertIn("三维图元", 包)

    def test_上下文调数学(self):
        信息 = 按任务("最速下降", "调数学")
        包 = 生成上下文(信息, "调数学")
        self.assertIn("## 4. 目标技能", 包)
        self.assertNotIn("--bg:", 包)


if __name__ == "__main__":
    unittest.main()
