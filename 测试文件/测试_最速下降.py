import math
import unittest

import 最速下降几何 as 几何
from 技能_最速下降 import 抽取参数, 构建场景, 核验, 渲染
from 场景协议 import 校验场景


class 最速下降测试(unittest.TestCase):
    def setUp(self):
        self.参数 = 抽取参数("画最速下降法的锯齿路径，精确线搜索，暗色背景")
        self.场景 = 构建场景(self.参数)
        self.λ1 = self.场景["problem"]["lambda1"]
        self.λ2 = self.场景["problem"]["lambda2"]
        self.起点 = tuple(self.场景["start"])
        self.步数 = self.场景["steps"]

    def test_默认路径与正交性(self):
        v = 几何.验证(self.λ1, self.λ2, self.起点, self.步数)
        self.assertEqual(len(v["sequence"]), self.步数 + 1)
        self.assertLess(v["max_orthogonality"], 1e-12)
        self.assertGreater(v["min_decrease"], 0)
        self.assertLess(v["max_line_search_error"], 1e-12)
        self.assertLess(v["max_tangency_error"], 1e-10)

    def test_精确步长公式(self):
        x, y = self.起点
        gx, gy = 几何.目标梯度(x, y, self.λ1, self.λ2)
        α = 几何.精确步长(x, y, self.λ1, self.λ2)
        manual = (gx * gx + gy * gy) / (self.λ1 * gx * gx + self.λ2 * gy * gy)
        self.assertAlmostEqual(α, manual, places=14)

    def test_递推与等值线(self):
        seq = 几何.迭代(self.λ1, self.λ2, self.起点, self.步数)
        for k in range(self.步数):
            a, b = seq[k], seq[k + 1]
            self.assertAlmostEqual(b["x"], a["x"] - a["alpha"] * a["gx"], places=12)
            self.assertAlmostEqual(b["y"], a["y"] - a["alpha"] * a["gy"], places=12)
            self.assertLess(b["f"], a["f"])
            # x_{k+1} 在 f=C_{k+1} 上
            self.assertAlmostEqual(
                几何.目标值(b["x"], b["y"], self.λ1, self.λ2), b["f"], places=12)

    def test_数值线搜索极小(self):
        seq = 几何.迭代(self.λ1, self.λ2, self.起点, self.步数)
        for k in range(self.步数):
            a, b = seq[k], seq[k + 1]
            for δ in (0.05 * a["alpha"], 0.2 * a["alpha"]):
                for s in (-1, 1):
                    fv = 几何.目标值(
                        a["x"] - (a["alpha"] + s * δ) * a["gx"],
                        a["y"] - (a["alpha"] + s * δ) * a["gy"],
                        self.λ1, self.λ2)
                    self.assertGreaterEqual(fv + 1e-12, b["f"])

    def test_改变条件数(self):
        参数 = dict(self.参数)
        参数["κ"] = 8.0
        s = 构建场景(参数)
        self.assertEqual(校验场景(s), [])
        self.assertEqual(核验(s).总体状态, "已核验")
        self.assertLess(s["expected"]["max_orthogonality"], 1e-12)

    def test_协议与独立核验(self):
        self.assertEqual(校验场景(self.场景), [])
        self.assertEqual(核验(self.场景).总体状态, "已核验")

    def test_渲染是单文件交互页(self):
        html = 渲染(self.场景)
        self.assertIn('id="path2d"', html)
        self.assertIn("最速下降", html)
        self.assertNotIn("__SCENE_JSON__", html)
        self.assertNotIn("__PAGE_TITLE__", html)


if __name__ == "__main__":
    unittest.main()
