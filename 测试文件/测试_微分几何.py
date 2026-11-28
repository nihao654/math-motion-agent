import math
import unittest

from 技能_微分几何 import 构建场景, 抽取参数, 核验, 渲染
from 核验_微分几何 import 第一基本形式, 曲线长度
from 场景协议 import 校验场景


class 微分几何测试(unittest.TestCase):
    def test_第一基本形式不随t变化(self):
        f0 = 第一基本形式(0.6, 0.8, 0.0)
        f1 = 第一基本形式(0.6, 0.8, 1.0)
        self.assertAlmostEqual(f0["E"], f1["E"], places=3)
        self.assertAlmostEqual(f0["G"], f1["G"], places=3)
        self.assertAlmostEqual(f0["F"], 0.0, places=4)
        self.assertAlmostEqual(f0["E"], math.cosh(0.8) ** 2, places=3)

    def test_曲线长度不变(self):
        l0 = 曲线长度(0.0, 0.7, -2.8, 2.8)
        l1 = 曲线长度(1.0, 0.7, -2.8, 2.8)
        self.assertAlmostEqual(l0, l1, places=3)

    def test_场景协议和核验(self):
        参数 = 抽取参数("证明螺旋面与悬链面等距，用亮色")
        self.assertEqual(参数["theme"], "light")
        场景 = 构建场景(参数)
        self.assertEqual(校验场景(场景), [])
        报告 = 核验(场景)
        self.assertIn(报告.总体状态, {"已核验", "数值核验"})

    def test_渲染包含证明步骤和主题(self):
        场景 = 构建场景({"theme": "dark"})
        html = 渲染(场景)
        self.assertIn("构造单参数曲面族", html)
        self.assertIn("themeToggle", html)
        self.assertIn("body.light", html)
        self.assertNotIn("__SCENE_JSON__", html)


if __name__ == "__main__":
    unittest.main()
