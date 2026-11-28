"""通用二维引擎与适配层测试。"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from 适配_二维 import 适配场景
from 渲染_通用二维 import 渲染视图
from 视图模型 import (三维图元字段说明, 三维图元类型, 图元字段说明, 图元类型,
                   空视图模型, 校验视图模型)


根目录 = Path(__file__).resolve().parents[1]
场景目录 = 根目录 / "展示素材" / "应用"
输出目录 = 根目录 / "输出"


def _载入(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class 测试_视图模型(unittest.TestCase):
    def test_空模型合法(self):
        self.assertEqual(校验视图模型(空视图模型("测试")), [])

    def test_坐标倒置(self):
        vm = 空视图模型("测试")
        vm["坐标"]["x"] = [2, -2]
        self.assertTrue(校验视图模型(vm))

    def test_含NaN(self):
        vm = 空视图模型("测试")
        vm["坐标"]["y"] = [float("nan"), 2]
        self.assertTrue(校验视图模型(vm))

    def test_未知图元(self):
        vm = 空视图模型("测试")
        vm["图元"] = [{"类型": "不存在的图元"}]
        self.assertTrue(校验视图模型(vm))

    def test_空曲线(self):
        vm = 空视图模型("测试")
        vm["图元"] = [{"类型": "曲线", "数据": [[0, 0]]}]
        self.assertTrue(校验视图模型(vm))

    def test_图元字段说明同步(self):
        self.assertEqual(set(图元字段说明), 图元类型)
        self.assertEqual(set(三维图元字段说明), 三维图元类型)


class 测试_适配器(unittest.TestCase):
    def _检查(self, path: Path):
        scene = _载入(path)
        vm = 适配场景(scene)
        self.assertIsNotNone(vm, f"{path.name} 没有适配器")
        self.assertEqual(校验视图模型(vm), [], f"{path.name} 视图模型不合法")
        html = 渲染视图(vm, 档位="精致")
        self.assertIn("SCENE", html)
        self.assertIn("view2d", html)
        self.assertNotIn("http://", html)
        self.assertNotIn("https://", html)
        return vm

    def test_水平集(self):
        self._检查(场景目录 / "水平集场景.json")

    def test_最速下降(self):
        self._检查(场景目录 / "最速下降场景.json")

    def test_牛顿法(self):
        self._检查(场景目录 / "牛顿法场景.json")

    def test_FONC(self):
        self._检查(场景目录 / "场景.json")

    def test_集合(self):
        self._检查(输出目录 / "集合_intersection_88b163.json")

    def test_线性变换(self):
        vm = self._检查(输出目录 / "线性变换场景.json")
        self.assertTrue(any(e["类型"] == "箭头" for e in vm["图元"]))

    def test_简略档(self):
        scene = _载入(场景目录 / "水平集场景.json")
        vm = 适配场景(scene)
        html = 渲染视图(vm, 档位="简略")
        self.assertIn('data-mode="简略"', html)
        self.assertNotIn('id="themeBtn"', html)
        self.assertNotIn('class="panel"', html)


if __name__ == "__main__":
    unittest.main()
