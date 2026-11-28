"""常微分方程：向量场与相轨线。"""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

from 适配_二维 import 向量场分类, 适配_向量场
from 场景协议 import 校验场景
from 渲染_通用二维 import 渲染视图
from 视图模型 import 校验视图模型

根目录 = Path(__file__).resolve().parents[1]
场景 = 根目录 / "展示素材" / "应用" / "常微分方程场景.json"


class 测试_向量场(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads(场景.read_text(encoding="utf-8"))
        self.vm = 适配_向量场(self.scene)
        m = self.scene["system"]["matrix"]
        self.tr = m[0][0] + m[1][1]
        self.det = m[0][0] * m[1][1] - m[0][1] * m[1][0]

    def test_场景协议(self):
        self.assertEqual(校验场景(self.scene), [])
        self.assertEqual(校验视图模型(self.vm), [])

    def test_特征量(self):
        self.assertAlmostEqual(self.tr, -0.4, places=12)
        self.assertAlmostEqual(self.det, 1.0, places=12)
        self.assertAlmostEqual(self.tr / 2, -0.2, places=12)
        self.assertAlmostEqual(math.sqrt(-(self.tr ** 2 - 4 * self.det)) / 2,
                               0.9797958971132712, places=9)
        self.assertEqual(向量场分类(self.tr, self.det, self.tr ** 2 - 4 * self.det), "稳定焦点")

    def test_轨线收敛且有限(self):
        curves = [e for e in self.vm["图元"] if e["类型"] == "曲线"]
        self.assertEqual(len(curves), 3)
        for e in curves:
            pts = e["数据"]
            self.assertTrue(all(math.isfinite(x) and math.isfinite(y) for x, y in pts))
            self.assertLess(math.hypot(*pts[-1]), math.hypot(*pts[0]))

    def test_面板(self):
        rows = {r["标签"]: r["值"] for block in self.vm["面板"] for r in block["行"]}
        self.assertIn("类型", rows)
        self.assertEqual(rows["类型"], "稳定焦点")

    def test_简略档控件(self):
        html = 渲染视图(self.vm, 档位="简略")
        self.assertEqual(html.count('id="playBtn"'), 1)
        self.assertEqual(html.count('type="range"'), 1)
        self.assertEqual(html.count('class="panel"'), 0)
        self.assertEqual(html.count("themeBtn"), 0)


if __name__ == "__main__":
    unittest.main()
