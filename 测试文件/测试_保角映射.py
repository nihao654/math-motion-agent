"""复变函数：保角映射 z²。"""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

from 适配_二维 import 复幂, 适配_保角映射
from 场景协议 import 校验场景
from 渲染_通用二维 import 渲染视图
from 视图模型 import 校验视图模型

根目录 = Path(__file__).resolve().parents[1]
场景 = 根目录 / "展示素材" / "应用" / "保角映射场景.json"


class 测试_保角映射(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads(场景.read_text(encoding="utf-8"))
        self.vm = 适配_保角映射(self.scene)

    def test_场景协议(self):
        self.assertEqual(校验场景(self.scene), [])
        self.assertEqual(校验视图模型(self.vm), [])

    def test_映射数值(self):
        w = 复幂(complex(1.0, 1.0), 2.0)
        self.assertAlmostEqual(w.real, 0.0, places=9)
        self.assertAlmostEqual(w.imag, 2.0, places=9)
        rows = {r["标签"]: r["值"] for block in self.vm["面板"] for r in block["行"]}
        self.assertEqual(rows["保角性"], "是（z=0 除外）")

    def test_交点仍正交(self):
        eps = 1e-6
        w0 = 复幂(complex(1.0, 0.0), 2.0)
        wx = 复幂(complex(1.0 + eps, 0.0), 2.0)
        wy = 复幂(complex(1.0, eps), 2.0)
        dx = complex(wx.real - w0.real, wx.imag - w0.imag)
        dy = complex(wy.real - w0.real, wy.imag - w0.imag)
        dot = dx.real * dy.real + dx.imag * dy.imag
        self.assertLess(abs(dot), 1e-6)

    def test_所有点有限(self):
        for e in self.vm["图元"]:
            if e["类型"] != "曲线":
                continue
            for x, y in e["数据"]:
                self.assertTrue(math.isfinite(x) and math.isfinite(y))

    def test_简略档控件(self):
        html = 渲染视图(self.vm, 档位="简略")
        self.assertEqual(html.count('id="playBtn"'), 1)
        self.assertEqual(html.count('type="range"'), 1)
        self.assertEqual(html.count('class="panel"'), 0)
        self.assertEqual(html.count("themeBtn"), 0)


if __name__ == "__main__":
    unittest.main()
