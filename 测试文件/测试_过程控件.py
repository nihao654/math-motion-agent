"""过程字段、出现时机、播放/进度条控件测试。"""
from __future__ import annotations

import unittest

from 适配_二维 import 适配_集合, 适配_水平集
from 适配_三维 import 适配三维场景
from 渲染_通用二维 import 渲染视图
from 渲染_通用三维 import 渲染三维
from 视图模型 import 空视图模型, 校验视图模型


def _带过程的视图模型() -> dict:
    vm = 空视图模型("过程测试")
    vm["过程"] = {"总步数": 8, "标签": "x⁰", "末标签": "x*", "模式": "步进"}
    vm["图元"] = [
        {"类型": "曲线", "数据": [[0, 0], [1, 1], [2, 0]],
         "样式": {"色": "accent", "宽": 2}, "出现": {"起": 0.0, "止": 1.0}, "渐进": True},
        {"类型": "散点", "点": [{"x": 1, "y": 1, "标签": "p", "色": "accent", "半径": 4}],
         "出现": {"起": 0.5, "止": 1.0}},
    ]
    return vm


class 测试_过程校验(unittest.TestCase):
    def test_总步数为0报错(self):
        vm = _带过程的视图模型()
        vm["过程"]["总步数"] = 0
        self.assertTrue(any("总步数" in e for e in 校验视图模型(vm)))

    def test_总步数为负报错(self):
        vm = _带过程的视图模型()
        vm["过程"]["总步数"] = -3
        self.assertTrue(any("总步数" in e for e in 校验视图模型(vm)))

    def test_模式非法报错(self):
        vm = _带过程的视图模型()
        vm["过程"]["模式"] = "乱写"
        self.assertTrue(any("模式" in e for e in 校验视图模型(vm)))

    def test_出现越界报错(self):
        vm = _带过程的视图模型()
        vm["图元"][0]["出现"] = {"起": 0.8, "止": 0.2}
        self.assertTrue(any("起 <= 止" in e for e in 校验视图模型(vm)))
        vm["图元"][0]["出现"] = {"起": -0.1, "止": 1.2}
        self.assertTrue(any("[0, 1]" in e for e in 校验视图模型(vm)))


class 测试_过程控件生成(unittest.TestCase):
    def test_有过程时生成播放控件(self):
        vm = _带过程的视图模型()
        html = 渲染视图(vm, 档位="简略")
        self.assertIn('id="playBtn"', html)
        self.assertIn('id="progress"', html)
        self.assertIn('id="progressOut"', html)
        self.assertIn('type="range"', html)
        self.assertEqual(html.count('type="range"'), 1)
        self.assertNotIn('class="panel"', html)
        self.assertNotIn('id="themeBtn"', html)

    def test_无过程时不生成播放控件(self):
        vm = 空视图模型("静态")
        vm["图元"] = [{"类型": "散点", "点": [{"x": 0, "y": 0, "色": "accent"}]}]
        html = 渲染视图(vm, 档位="简略")
        self.assertNotIn('id="playBtn"', html)
        self.assertEqual(html.count('type="range"'), 0)

    def test_精致档有面板也有过程(self):
        vm = _带过程的视图模型()
        vm["面板"] = [{"标题": "读数", "行": [{"标签": "k", "值": "1 / 8"}]}]
        html = 渲染视图(vm, 档位="精致")
        self.assertIn('id="playBtn"', html)
        self.assertIn('id="progress"', html)
        self.assertIn('id="themeBtn"', html)
        self.assertIn('class="panel"', html)
        self.assertEqual(html.count('type="range"'), 1)


class 测试_适配器过程(unittest.TestCase):
    def test_水平集有过程(self):
        scene = {
            "type": "level_set_geometry",
            "title": "水平集",
            "function": {"a": 0.8, "saddle": [0, 0, 0.427], "wells": [[1, 0, -0.01], [-1, 0, -0.01]]},
            "level": 0.3,
            "reference_levels": [0.15, 0.3, 0.6],
            "checks": [],
            "steps": [],
        }
        vm = 适配_水平集(scene)
        self.assertIsNotNone(vm["过程"])
        self.assertEqual(vm["过程"]["模式"], "连续")
        html = 渲染视图(vm, 档位="简略")
        self.assertIn('id="playBtn"', html)
        self.assertEqual(html.count('type="range"'), 1)

    def test_集合无过程(self):
        scene = {
            "type": "set_theory_visualization",
            "title": "集合",
            "diagram": "venn",
            "sets": [{"name": "A", "elements": [1, 2]}, {"name": "B", "elements": [2, 3]}],
            "universe": [1, 2, 3],
            "result": [2],
            "result_display": "{2}",
            "checks": [],
            "steps": [],
        }
        vm = 适配_集合(scene)
        self.assertIsNone(vm.get("过程"))
        html = 渲染视图(vm, 档位="简略")
        self.assertNotIn('id="playBtn"', html)

    def test_三维拓扑有过程(self):
        scene = {
            "type": "topology_surface_3d",
            "title": "拓扑",
            "default": "mobius",
            "surfaces": {"mobius": {"kind": "mobius", "R": 2.0, "w": 0.8,
                                     "uSegments": 24, "vSegments": 8,
                                     "color": "#2cc9b8", "facts": {}}},
            "subtitle": "",
            "notes": "",
        }
        vm = 适配三维场景(scene)
        self.assertIsNotNone(vm["过程"])
        html = 渲染三维(vm, 档位="简略")
        self.assertIn('id="playBtn"', html)
        self.assertEqual(html.count('type="range"'), 1)


if __name__ == "__main__":
    unittest.main()
