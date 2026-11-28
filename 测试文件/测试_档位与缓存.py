"""渲染档位、场景缓存、token 用量字段测试。"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from 场景缓存 import 场景缓存键, 请求键, 写入, 读取, 引擎版本
from 场景协议 import 校验场景
from 智能体主循环 import 看见变换智能体
from 模型客户端 import 兼容大模型, 模拟模型


根目录 = Path(__file__).resolve().parents[1]
场景路径 = 根目录 / "展示素材" / "应用" / "水平集场景.json"


class 测试_档位协议(unittest.TestCase):
    def _场景(self):
        return json.loads(场景路径.read_text(encoding="utf-8"))

    def test_旧场景无档位仍合法(self):
        scene = self._场景()
        scene.pop("渲染档位", None)
        self.assertEqual(校验场景(scene), [])

    def test_精致档合法(self):
        scene = self._场景()
        scene["渲染档位"] = "精致"
        self.assertEqual(校验场景(scene), [])

    def test_非法档位(self):
        scene = self._场景()
        scene["渲染档位"] = "豪华"
        self.assertTrue(any("渲染档位" in e for e in 校验场景(scene)))


class 测试_缓存键(unittest.TestCase):
    def test_归一化与顺序无关(self):
        a = 场景缓存键("  A={1,2}，求 A∩B ", {"b": 2, "a": 1}, "简略")
        b = 场景缓存键("A={1,2}，求 A∩B", {"a": 1, "b": 2}, "简略")
        self.assertEqual(a, b)

    def test_档位与版本影响键(self):
        base = 场景缓存键("请求", {}, "简略")
        self.assertNotEqual(base, 场景缓存键("请求", {}, "精致"))
        self.assertNotEqual(base, 场景缓存键("请求", {}, "简略", "9.9"))
        self.assertNotEqual(base, 场景缓存键("请求", {}, "简略", 引擎版本 + "-x"))

    def test_请求键归一化(self):
        a = 请求键("  A={1,2}，求 A∩B ", "简略")
        b = 请求键("A={1,2}，求 A∩B", "简略")
        self.assertEqual(a, b)

    def test_换措辞不命中请求键(self):
        a = 请求键("请画最速下降路径", "简略")
        b = 请求键("画最速下降路径", "简略")
        self.assertNotEqual(a, b)

    def test_读写(self):
        with tempfile.TemporaryDirectory() as d:
            key = 场景缓存键("请求", {"a": 1}, "简略")
            self.assertIsNone(读取(key, d))
            写入(key, "<html>ok</html>", {"type": "x"}, d)
            got = 读取(key, d)
            self.assertIsNotNone(got)
            self.assertEqual(got[0], "<html>ok</html>")
            self.assertEqual(got[1]["type"], "x")


class 测试_主循环缓存(unittest.TestCase):
    def test_第二次命中缓存(self):
        with tempfile.TemporaryDirectory() as d:
            agent = 看见变换智能体(模型=模拟模型(), 输出目录=d)
            r1 = agent.运行("A={1,2}, B={2,3}，求 A∩B")
            self.assertFalse(r1.命中缓存)
            self.assertIn(r1.渲染档位, {"简略", "精致"})
            r2 = agent.运行("A={1,2}, B={2,3}，求 A∩B")
            self.assertTrue(r2.命中缓存)
            record = json.loads((Path(d) / "运行记录.json").read_text(encoding="utf-8"))
            last = record["运行"][-1]
            for key in ("token用量", "渲染档位", "命中缓存"):
                self.assertIn(key, last)
            self.assertTrue(last["命中缓存"])

    def test_默认精致(self):
        with tempfile.TemporaryDirectory() as d:
            agent = 看见变换智能体(模型=模拟模型(), 输出目录=d)
            r = agent.运行("A={1,2}, B={2,3}，求 A∩B")
            self.assertEqual(r.渲染档位, "精致")

    def test_精致关键词(self):
        with tempfile.TemporaryDirectory() as d:
            agent = 看见变换智能体(模型=模拟模型(), 输出目录=d)
            r = agent.运行("A={1,2}, B={2,3}，求 A∩B，精致版")
            self.assertEqual(r.渲染档位, "精致")

    def test_简略关键词(self):
        with tempfile.TemporaryDirectory() as d:
            agent = 看见变换智能体(模型=模拟模型(), 输出目录=d)
            r = agent.运行("A={1,2}, B={2,3}，求 A∩B，简略版")
            self.assertEqual(r.渲染档位, "简略")

    def test_换措辞不命中缓存(self):
        with tempfile.TemporaryDirectory() as d:
            agent = 看见变换智能体(模型=模拟模型(), 输出目录=d)
            r1 = agent.运行("A={1,2}, B={2,3}，求 A∩B")
            r2 = agent.运行("求 A={1,2} 和 B={2,3} 的交集")
            self.assertFalse(r1.命中缓存)
            self.assertFalse(r2.命中缓存)


class 测试_模型参数(unittest.TestCase):
    def test_最大输出(self):
        m = 兼容大模型("http://example.invalid", "k", "m", 最大输出=123)
        self.assertEqual(m.最大输出, 123)
        self.assertIsNone(m.最近用量)


if __name__ == "__main__":
    unittest.main()
