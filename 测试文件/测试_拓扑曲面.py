import math
import unittest

from 技能_拓扑曲面 import 构建场景, 抽取参数, 核验, 渲染
from 场景协议 import 校验场景
from 核验_拓扑曲面 import 莫比乌斯法向量, 克莱因法向量


class 拓扑曲面测试(unittest.TestCase):
    def test_法向量走一圈反向(self):
        n0 = 莫比乌斯法向量(0.0)
        n1 = 莫比乌斯法向量(2 * math.pi)
        dot = sum(a * b for a, b in zip(n0, n1))
        self.assertAlmostEqual(dot, -1.0, places=9)

    def test_克莱因瓶法向量走一圈反向(self):
        n0 = 克莱因法向量(0.7, 0.45)
        n1 = 克莱因法向量(0.7 + 2 * math.pi, -0.45)
        dot = sum(a * b for a, b in zip(n0, n1))
        self.assertAlmostEqual(dot, -1.0, places=6)

    def test_参数抽取和主题(self):
        参数 = 抽取参数("画出 Möbius 带，用亮色背景")
        self.assertEqual(参数["surface"], "mobius")
        self.assertEqual(参数["theme"], "light")
        参数2 = 抽取参数("生成一个 Klein 瓶，演示它只有一个面")
        self.assertEqual(参数2["surface"], "klein")

    def test_Klein场景协议和核验(self):
        场景 = 构建场景({"surface": "klein", "theme": "dark"})
        self.assertEqual(校验场景(场景), [])
        报告 = 核验(场景)
        self.assertEqual(报告.总体状态, "已核验")
        self.assertEqual(场景["输出名"], "克莱因瓶演示.html")

    def test_场景协议和核验(self):
        场景 = 构建场景({"surface": "torus", "theme": "dark"})
        self.assertEqual(校验场景(场景), [])
        self.assertEqual(场景["theme"], "dark")
        报告 = 核验(场景)
        self.assertEqual(报告.总体状态, "已核验")

    def test_渲染带主题切换(self):
        场景 = 构建场景({"surface": "sphere", "theme": "light"})
        html = 渲染(场景)
        self.assertIn("themeToggle", html)
        self.assertIn("body.light", html)
        self.assertIn("拓扑事实", html)
        self.assertNotIn("__SCENE_JSON__", html)


if __name__ == "__main__":
    unittest.main()
