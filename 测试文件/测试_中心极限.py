"""概率论与数理统计：中心极限定理。"""
from __future__ import annotations

import json
import math
import random
import unittest
from pathlib import Path

from 适配_二维 import 标准正态, 适配_中心极限
from 场景协议 import 校验场景
from 渲染_通用二维 import 渲染视图
from 视图模型 import 校验视图模型

根目录 = Path(__file__).resolve().parents[1]
场景 = 根目录 / "展示素材" / "应用" / "中心极限定理场景.json"


class 测试_中心极限(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads(场景.read_text(encoding="utf-8"))
        self.vm = 适配_中心极限(self.scene)

    def test_场景协议(self):
        self.assertEqual(校验场景(self.scene), [])
        self.assertEqual(校验视图模型(self.vm), [])

    def test_均值和标准差(self):
        self.assertAlmostEqual(self.scene["expected"]["mean"], 0.5, places=12)
        self.assertAlmostEqual(self.scene["expected"]["std"], 1 / math.sqrt(12), places=12)
        self.assertAlmostEqual(标准正态(0.0), 1 / math.sqrt(2 * math.pi), places=12)

    def test_直方图柱高和(self):
        polys = [e for e in self.vm["图元"] if e["类型"] == "多边形"
                 and abs(e["出现"]["起"] - 1.0) < 1e-12]
        total = sum(max(y for _, y in e["顶点"]) for e in polys)
        self.assertLess(abs(total - self.scene["samples"]), 1)

    def test_偏度和峰度(self):
        d = self.scene["distribution"]
        frames = self.scene["nFrames"]
        n = frames[-1]
        rng = random.Random(self.scene["seed"])
        maxN = max(frames)
        data = [rng.uniform(d["a"], d["b"]) for _ in range(self.scene["samples"] * maxN)]
        mu = (d["a"] + d["b"]) / 2
        sigma = (d["b"] - d["a"]) / math.sqrt(12)
        zs = []
        for g in range(self.scene["samples"]):
            s = sum(data[g * maxN:g * maxN + n])
            zs.append((s - n * mu) / (sigma * math.sqrt(n)))
        skew = sum(z ** 3 for z in zs) / len(zs)
        kurt = sum(z ** 4 for z in zs) / len(zs)
        self.assertLess(abs(skew), 0.3)
        self.assertLess(abs(kurt - 3.0), 0.5)

    def test_同种子一致(self):
        vm2 = 适配_中心极限(self.scene)
        p1 = [e for e in self.vm["图元"] if e["类型"] == "多边形"]
        p2 = [e for e in vm2["图元"] if e["类型"] == "多边形"]
        self.assertEqual(p1, p2)

    def test_简略档控件(self):
        html = 渲染视图(self.vm, 档位="简略")
        self.assertEqual(html.count('id="playBtn"'), 1)
        self.assertEqual(html.count('type="range"'), 1)
        self.assertEqual(html.count('class="panel"'), 0)
        self.assertEqual(html.count("themeBtn"), 0)


if __name__ == "__main__":
    unittest.main()
