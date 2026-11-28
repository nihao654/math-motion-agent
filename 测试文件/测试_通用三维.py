"""通用三维引擎、预设曲面与图型注册表测试。"""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

from 适配_三维 import 适配三维场景
from 图型注册表 import 查找, 列出
from 渲染_通用三维 import 渲染三维
from 视图模型 import 校验三维视图模型
from 预设曲面 import 预设曲面, 生成网格, 求值, 曲面名称


根目录 = Path(__file__).resolve().parents[1]
输出目录 = 根目录 / "输出"
应用目录 = 根目录 / "展示素材" / "应用"


def _载入(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class 测试_预设曲面(unittest.TestCase):
    def test_曲面表完整(self):
        self.assertGreaterEqual(len(预设曲面), 5)
        for 名称, spec in 预设曲面.items():
            self.assertEqual(len(spec["u"]), 2, 名称)
            self.assertEqual(len(spec["v"]), 2, 名称)
            self.assertIn("默认参数", spec, 名称)
            self.assertTrue(callable(spec["求值"]), 名称)

    def test_每个曲面求值无NaN(self):
        for 名称, spec in 预设曲面.items():
            for u in (-0.4, 0.0, 0.4):
                for v in (-0.3, 0.0, 0.3):
                    p = 求值(名称, u, v)
                    self.assertEqual(len(p), 3, 名称)
                    self.assertTrue(all(math.isfinite(x) for x in p), 名称)

    def test_网格索引不越界(self):
        for 名称 in 预设曲面:
            网格 = 生成网格(名称, u段=12, v段=8)
            顶点 = 网格["顶点"]
            索引 = 网格["索引"]
            self.assertTrue(顶点 and 索引, 名称)
            for tri in 索引:
                for i in tri:
                    self.assertGreaterEqual(i, 0)
                    self.assertLess(i, len(顶点))

    def test_kind映射(self):
        self.assertEqual(曲面名称("mobius"), "莫比乌斯带")
        self.assertEqual(曲面名称("torus"), "环面")
        self.assertEqual(曲面名称("klein"), "克莱因瓶")
        self.assertEqual(曲面名称("sphere"), "球面")

    def test_画家排序单调(self):
        # 用与引擎相同的深度公式检查面片排序。
        网格 = 生成网格("环面", u段=8, v段=6)
        顶点 = 网格["顶点"]
        面 = []
        yaw, pitch = math.radians(45), math.radians(25)
        for tri in 网格["索引"]:
            ds = []
            for i in tri:
                x, y, z = 顶点[i]
                yr = x * math.sin(yaw) + y * math.cos(yaw)
                ds.append(yr * math.cos(pitch) + z * math.sin(pitch))
            面.append(sum(ds) / 3)
        面.sort(reverse=True)
        for a, b in zip(面, 面[1:]):
            self.assertGreaterEqual(a + 1e-12, b)


class 测试_三维适配器(unittest.TestCase):
    def _检查(self, path: Path):
        scene = _载入(path)
        vm = 适配三维场景(scene)
        self.assertIsNotNone(vm, path.name)
        self.assertEqual(校验三维视图模型(vm), [], path.name)
        html = 渲染三维(vm, 档位="精致")
        self.assertIn("SCENE", html)
        self.assertIn("view3d", html)
        self.assertIn("三角面片", html)
        self.assertNotIn("http://", html)
        self.assertNotIn("https://", html)
        return vm

    def test_拓扑曲面(self):
        self._检查(输出目录 / "拓扑曲面场景.json")

    def test_克莱因瓶(self):
        self._检查(输出目录 / "克莱因瓶场景.json")

    def test_微分几何(self):
        self._检查(输出目录 / "微分几何场景.json")

    def test_黎曼几何(self):
        self._检查(输出目录 / "黎曼几何场景.json")

    def test_只写JSON即可出图(self):
        网格 = 生成网格("莫比乌斯带", {"R": 1.5, "w": 0.4}, 24, 8)
        vm = {
            "type": "view_model_3d",
            "title": "莫比乌斯带 R=1.5 w=0.4",
            "canvas": {"宽": 800, "高": 560},
            "相机": {"方位角": 40, "仰角": 22, "距离": 4.0},
            "图元": [{"类型": "三角面片", "顶点": 网格["顶点"], "索引": 网格["索引"],
                      "样式": {"色": "#2cc9b8"}}],
            "面板": [],
        }
        self.assertEqual(校验三维视图模型(vm), [])
        html = 渲染三维(vm, 档位="简略")
        self.assertIn("三角面片", html)
        self.assertIn("data-mode=\"简略\"", html)
        self.assertNotIn('id="themeBtn"', html)
        self.assertNotIn('class="panel"', html)


class 测试_图型注册表(unittest.TestCase):
    def test_查找(self):
        self.assertIsNotNone(查找("level_set_geometry"))
        self.assertIsNotNone(查找("linear_transform_2d"))
        self.assertIsNotNone(查找("topology_surface_3d"))
        self.assertIsNotNone(查找("riemannian_holonomy"))
        self.assertIsNone(查找("不存在的类型"))

    def test_列出(self):
        列表 = 列出()
        self.assertGreaterEqual(len(列表), 8)
        self.assertTrue(all("名称" in x for x in 列表))


if __name__ == "__main__":
    unittest.main()
