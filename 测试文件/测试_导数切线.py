"""数学分析：导数 = 割线趋于切线。"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from 适配_二维 import 导数df, 导数f, 割线斜率, 适配_导数切线
from 场景协议 import 校验场景
from 渲染_通用二维 import 渲染视图
from 视图模型 import 校验视图模型

根目录 = Path(__file__).resolve().parents[1]
场景 = 根目录 / "展示素材" / "应用" / "导数切线场景.json"


def _载入() -> dict:
    return json.loads(场景.read_text(encoding="utf-8"))


class 测试_导数切线(unittest.TestCase):
    def setUp(self):
        self.scene = _载入()
        self.vm = 适配_导数切线(self.scene)

    def test_场景协议(self):
        self.assertEqual(校验场景(self.scene), [])
        self.assertEqual(校验视图模型(self.vm), [])

    def test_数值(self):
        self.assertAlmostEqual(导数f(1.0, -3.0, 1.0), -2.0, places=12)
        self.assertAlmostEqual(导数df(1.0, -3.0, 1.0), 0.0, places=12)
        self.assertAlmostEqual(割线斜率(1.0, -3.0, 1.0, 1.0), 4.0, places=12)
        self.assertAlmostEqual(割线斜率(1.0, -3.0, 1.0, 0.01), 0.0301, places=4)
        self.assertAlmostEqual(float(self.scene["expected"]["secantSlopeAtHMin"]), 0.0301, places=4)

    def test_过程与帧(self):
        self.assertEqual(self.vm["过程"]["总步数"], 100)
        self.assertEqual(self.vm["过程"]["模式"], "连续")
        frames = [e for e in self.vm["图元"] if e.get("出现", {}).get("起", 0) > 0]
        self.assertGreater(len(frames), 100)

    def test_简略档控件(self):
        html = 渲染视图(self.vm, 档位="简略")
        self.assertEqual(html.count('id="playBtn"'), 1)
        self.assertEqual(html.count('type="range"'), 1)
        self.assertEqual(html.count('class="panel"'), 0)
        self.assertEqual(html.count("themeBtn"), 0)

    def test_精致档面板(self):
        html = 渲染视图(self.vm, 档位="精致")
        self.assertIn('class="panel"', html)
        self.assertIn('id="playBtn"', html)


if __name__ == "__main__":
    unittest.main()
