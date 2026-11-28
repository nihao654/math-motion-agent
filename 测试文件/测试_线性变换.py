import unittest

from 技能_线性变换 import 构建场景, 抽取参数, 核验, 渲染
from 场景协议 import 校验场景
from 核验_线性变换 import 矩阵度量


class 线性变换测试(unittest.TestCase):
    def test_矩阵度量(self):
        M = 矩阵度量([[1.4, 0.8], [0.2, 1.1]])
        self.assertAlmostEqual(M["determinant"], 1.38)
        self.assertAlmostEqual(M["trace"], 2.5)
        self.assertAlmostEqual(M["area_scale"], 1.38)
        self.assertEqual(M["orientation"], "保持")
        self.assertEqual(M["basis_images"]["e1"], [1.4, 0.2])
        self.assertEqual(M["basis_images"]["e2"], [0.8, 1.1])

    def test_参数抽取(self):
        参数 = 抽取参数("把矩阵 [[1.4,0.8],[0.2,1.1]] 画出来")
        self.assertEqual(参数["matrix"], [[1.4, 0.8], [0.2, 1.1]])
        暗色 = 抽取参数("把矩阵 [[1.4,0.8],[0.2,1.1]] 画出来，用暗色背景")
        self.assertEqual(暗色["theme"], "dark")

    def test_场景协议通过(self):
        场景 = 构建场景(抽取参数("矩阵 [[1.4,0.8],[0.2,1.1]]"))
        self.assertEqual(校验场景(场景), [])

    def test_独立核验通过(self):
        场景 = 构建场景(抽取参数("矩阵 [[1.4,0.8],[0.2,1.1]]"))
        报告 = 核验(场景)
        self.assertEqual(报告.总体状态, "已核验")

    def test_渲染HTML(self):
        场景 = 构建场景(抽取参数("矩阵 [[1.4,0.8],[0.2,1.1]]"))
        html = 渲染(场景)
        self.assertIn("线性变换", html)
        self.assertIn('<canvas id="canvas"', html)
        self.assertIn("themeToggle", html)
        self.assertIn("body.dark", html)
        self.assertNotIn("__SCENE_JSON__", html)


if __name__ == "__main__":
    unittest.main()
