"""高等代数与解析几何：特征值与特征向量。"""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

from 适配_二维 import 特征分解, 适配_特征向量
from 场景协议 import 校验场景
from 渲染_通用二维 import 渲染视图
from 视图模型 import 校验视图模型

根目录 = Path(__file__).resolve().parents[1]
场景 = 根目录 / "展示素材" / "应用" / "特征向量场景.json"


class 测试_特征向量(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads(场景.read_text(encoding="utf-8"))
        self.vm = 适配_特征向量(self.scene)
        self.tr, self.det, self.l1, self.l2, self.v1, self.v2 = 特征分解(self.scene["matrix"])

    def test_场景协议(self):
        self.assertEqual(校验场景(self.scene), [])
        self.assertEqual(校验视图模型(self.vm), [])

    def test_特征值(self):
        self.assertAlmostEqual(self.tr, 4.0, places=12)
        self.assertAlmostEqual(self.det, 3.0, places=12)
        self.assertAlmostEqual(self.l1, 1.0, places=12)
        self.assertAlmostEqual(self.l2, 3.0, places=12)

    def test_特征向量(self):
        self.assertAlmostEqual(abs(self.v1[0]), 1 / math.sqrt(2), places=12)
        self.assertAlmostEqual(abs(self.v1[1]), 1 / math.sqrt(2), places=12)
        self.assertAlmostEqual(abs(self.v2[0]), 1 / math.sqrt(2), places=12)
        self.assertAlmostEqual(abs(self.v2[1]), 1 / math.sqrt(2), places=12)
        A = self.scene["matrix"]
        for v, lam in ((self.v1, self.l1), (self.v2, self.l2)):
            Av = [A[0][0] * v[0] + A[0][1] * v[1], A[1][0] * v[0] + A[1][1] * v[1]]
            self.assertLess(abs(Av[0] - lam * v[0]), 1e-9)
            self.assertLess(abs(Av[1] - lam * v[1]), 1e-9)

    def test_末帧椭圆半轴(self):
        curves = [e for e in self.vm["图元"] if e["类型"] == "曲线"
                  and e.get("出现", {}).get("起", 0) >= 0.99]
        self.assertTrue(curves)
        pts = curves[-1]["数据"]
        radii = [math.hypot(x, y) for x, y in pts]
        self.assertAlmostEqual(max(radii), 3.0, places=6)
        self.assertAlmostEqual(min(radii), 1.0, places=6)

    def test_简略档控件(self):
        html = 渲染视图(self.vm, 档位="简略")
        self.assertEqual(html.count('id="playBtn"'), 1)
        self.assertEqual(html.count('type="range"'), 1)
        self.assertEqual(html.count('class="panel"'), 0)
        self.assertEqual(html.count("themeBtn"), 0)


if __name__ == "__main__":
    unittest.main()
