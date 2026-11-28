import math
import unittest

import 水平集几何 as 几何
from 技能_水平集 import 抽取参数, 构建场景, 核验, 渲染
from 场景协议 import 校验场景


class 水平集测试(unittest.TestCase):
    def setUp(self):
        self.参数 = 抽取参数("画图解释水平集、等高线及其参数化，用暗色背景")
        self.场景 = 构建场景(self.参数)
        self.C = self.场景["level"]

    def test_默认C有两条分支(self):
        self.assertAlmostEqual(self.C, 0.30, places=6)
        self.assertEqual(self.场景["expected"]["components"], 2)
        self.assertEqual(几何.连通分支数(self.C), 2)
        分支 = 几何.轮廓(self.C)
        self.assertEqual(len(分支), 2)
        # 左支平均 x < 0，右支平均 x > 0
        平均 = [sum(p[0] for p in b["points"]) / len(b["points"]) for b in 分支]
        self.assertLess(平均[0], 0)
        self.assertGreater(平均[1], 0)

    def test_水平集点回代(self):
        for b in 几何.轮廓(self.C):
            for x, y in b["points"]:
                self.assertLess(abs(几何.目标值(x, y) - self.C), 1e-12)

    def test_参数化切向正交(self):
        for b in 几何.轮廓(self.C):
            for k in range(32):
                p, t = 几何.取点与切向(b["points"], k / 32, self.C)
                self.assertLess(abs(几何.目标值(*p) - self.C), 1e-12)
                g = 几何.目标梯度(*p)
                self.assertLess(abs(g[0] * t[0] + g[1] * t[1]), 1e-12)

    def test_鞍点与谷底(self):
        self.assertAlmostEqual(几何.目标值(0, 0), 1 - 2 * math.exp(-1 / 0.8), places=12)
        for w in 几何.井:
            self.assertAlmostEqual(几何.目标值(*w), -math.exp(-4 / 0.8), places=12)

    def test_高于鞍点合并成一条(self):
        self.assertEqual(len(几何.轮廓(0.65)), 1)
        self.assertEqual(几何.连通分支数(0.65), 1)
        self.assertEqual(len(几何.轮廓(0.40)), 2)

    def test_梯度公式与数值差分(self):
        for x, y in [(-1.4, 0.3), (0.0, 0.8), (1.2, -0.5)]:
            a = 几何.目标梯度(x, y)
            b = 几何.数值梯度(x, y)
            self.assertLess(abs(a[0] - b[0]), 1e-5)
            self.assertLess(abs(a[1] - b[1]), 1e-5)

    def test_协议与独立核验(self):
        self.assertEqual(校验场景(self.场景), [])
        self.assertEqual(核验(self.场景).总体状态, "已核验")

    def test_渲染是单文件交互页(self):
        html = 渲染(self.场景)
        self.assertIn('id="view3d"', html)
        self.assertIn('id="map2d"', html)
        self.assertIn("水平集", html)
        self.assertNotIn("__SCENE_JSON__", html)
        self.assertNotIn("__PAGE_TITLE__", html)


if __name__ == "__main__":
    unittest.main()
