import math
import unittest

import 牛顿法几何 as 几何
from 技能_牛顿法 import 抽取参数, 构建场景, 核验, 渲染
from 场景协议 import 校验场景


class 牛顿法测试(unittest.TestCase):
    def setUp(self):
        self.参数 = 抽取参数("牛顿法 vs 最速下降，二次型一步收敛，暗色背景")
        self.场景 = 构建场景(self.参数)
        self.λ1 = self.场景["problem"]["lambda1"]
        self.λ2 = self.场景["problem"]["lambda2"]
        self.起点 = tuple(self.场景["start"])
        self.步数 = self.场景["sd_steps"]

    def test_牛顿一步到零(self):
        v = 几何.验证(self.λ1, self.λ2, self.起点, self.步数)
        self.assertLess(v["newton"]["error"], 1e-12)
        self.assertLess(v["newton"]["residual"], 1e-12)
        self.assertAlmostEqual(v["newton"]["x"], 0.0, places=12)
        self.assertAlmostEqual(v["newton"]["y"], 0.0, places=12)

    def test_牛顿方向就是到x星(self):
        v = 几何.验证(self.λ1, self.λ2, self.起点, self.步数)
        d = v["newton"]["direction"]
        self.assertAlmostEqual(d[0], -self.起点[0], places=12)
        self.assertAlmostEqual(d[1], -self.起点[1], places=12)

    def test_负梯度垂直等高线(self):
        x, y = self.起点
        gx, gy = 几何.目标梯度(x, y, self.λ1, self.λ2)
        t = (-gy / math.hypot(gx, gy), gx / math.hypot(gx, gy))
        self.assertAlmostEqual(gx * t[0] + gy * t[1], 0.0, places=12)

    def test_最速下降路径与正交性(self):
        v = 几何.验证(self.λ1, self.λ2, self.起点, self.步数)
        sd = v["sd"]
        self.assertLess(sd["max_orthogonality"], 1e-12)
        self.assertGreater(sd["min_decrease"], 0)
        self.assertEqual(len(sd["points"]), self.步数 + 1)
        self.assertGreater(sd["final_error"], 1e-9)
        self.assertGreater(v["newton"]["angle_to_sd"], 1.0)

    def test_特征方向一步条件(self):
        v = 几何.验证(self.λ1, self.λ2, (2.6, 0.0), 6)
        self.assertTrue(v["eigen_start"])
        p1 = v["sd"]["points"][1]
        self.assertLess(math.hypot(p1["x"], p1["y"]), 1e-9)
        v2 = 几何.验证(self.λ1, self.λ2, (2.6, 1.6), 6)
        self.assertFalse(v2["eigen_start"])
        q1 = v2["sd"]["points"][1]
        self.assertGreater(math.hypot(q1["x"], q1["y"]), 1e-9)

    def test_改变条件数(self):
        参数 = dict(self.参数)
        参数["κ"] = 8.0
        s = 构建场景(参数)
        self.assertEqual(校验场景(s), [])
        self.assertEqual(核验(s).总体状态, "已核验")

    def test_协议与核验(self):
        self.assertEqual(校验场景(self.场景), [])
        self.assertEqual(核验(self.场景).总体状态, "已核验")

    def test_渲染(self):
        html = 渲染(self.场景)
        self.assertIn('id="path2d"', html)
        self.assertIn("牛顿法", html)
        self.assertNotIn("__SCENE_JSON__", html)
        self.assertNotIn("__PAGE_TITLE__", html)


if __name__ == "__main__":
    unittest.main()
