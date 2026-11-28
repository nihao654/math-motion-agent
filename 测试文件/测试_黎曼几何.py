import math
import unittest

from 技能_黎曼几何 import 抽取参数, 构建场景, 核验, 渲染
from 核验_黎曼几何 import 平行移动向量, 球面点, 数值holonomy, 理论holonomy
from 场景协议 import 校验场景


class 黎曼几何测试(unittest.TestCase):
    def test_holonomy_公式与数值积分一致(self):
        theta = math.radians(45)
        self.assertAlmostEqual(理论holonomy(theta), 1.8403023690, places=8)
        self.assertAlmostEqual(理论holonomy(theta), 数值holonomy(theta), places=6)

    def test_平行移动保持单位长度与切向(self):
        theta = math.radians(60)
        for t in (0.0, 0.2, 0.5, 0.8, 1.0):
            p = 球面点(theta, 2 * math.pi * t)
            v = 平行移动向量(theta, t)
            self.assertAlmostEqual(math.sqrt(sum(x * x for x in v)), 1.0, places=9)
            self.assertAlmostEqual(sum(a * b for a, b in zip(p, v)), 0.0, places=9)

    def test_场景协议和核验(self):
        参数 = 抽取参数("黎曼几何：纬度 60°，用亮色背景")
        self.assertEqual(参数["latitude_deg"], 60)
        self.assertEqual(参数["theme"], "light")
        场景 = 构建场景(参数)
        self.assertEqual(校验场景(场景), [])
        self.assertEqual(核验(场景).总体状态, "已核验")

    def test_渲染包含3D球面与主题(self):
        场景 = 构建场景({"latitude_deg": 45, "radius": 1, "theme": "dark"})
        html = 渲染(场景)
        self.assertIn('<canvas id="canvas"', html)
        self.assertIn("Holonomy", html)
        self.assertIn("themeToggle", html)
        self.assertNotIn("__SCENE_JSON__", html)


if __name__ == "__main__":
    unittest.main()
