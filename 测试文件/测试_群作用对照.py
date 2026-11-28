"""近世代数：平面 D4 与立体 A4 的群作用对照。"""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

from 适配_三维 import (_mat3乘, _同矩阵3, 四面体旋转群, 平面二面体,
                   适配_群作用对照)
from 场景协议 import 校验场景
from 渲染_通用三维 import 渲染双画布

根目录 = Path(__file__).resolve().parents[1]
场景 = 根目录 / "展示素材" / "应用" / "群作用对照场景.json"


def _行列式3(M):
    return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
            - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))


def _转置(M):
    return [[M[j][i] for j in range(3)] for i in range(3)]


class 测试_群作用对照(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads(场景.read_text(encoding="utf-8"))
        self.vm = 适配_群作用对照(self.scene)
        self.D4 = 平面二面体(4, [1.5, 0.0])
        self.A4 = 四面体旋转群(1.6)

    def test_场景协议(self):
        self.assertEqual(校验场景(self.scene), [])

    def test_D4_数值(self):
        matrices = [M for _, M in self.D4["元素"]]
        self.assertEqual(len(matrices), 8)
        for i in range(len(matrices)):
            for j in range(i + 1, len(matrices)):
                self.assertGreater(max(abs(matrices[i][a][b] - matrices[j][a][b])
                                       for a in range(2) for b in range(2)), 1e-9)
        expected = [[1.5, 0.0], [0.0, 1.5], [-1.5, 0.0], [0.0, -1.5]]
        for q in self.D4["轨道"]:
            self.assertTrue(any(math.hypot(q[0] - e[0], q[1] - e[1]) < 1e-9 for e in expected))
        self.assertEqual(len(self.D4["轨道"]), 4)
        self.assertEqual(self.D4["稳定子"], 2)
        self.assertEqual(4 * 2, self.D4["阶"])

    def test_Dn参数化(self):
        for n in (3, 5, 6):
            D = 平面二面体(n, [1.5, 0.0])
            self.assertEqual(len(D["元素"]), 2 * n)
            self.assertEqual(len(D["轨道"]), n)
            self.assertEqual(D["稳定子"], 2)
            self.assertEqual(len(D["轨道"]) * D["稳定子"], D["阶"])

    def test_A4_矩阵性质(self):
        mats = [M for M, _ in self.A4["矩阵"]]
        self.assertEqual(len(mats), 12)
        for M in mats:
            self.assertAlmostEqual(_行列式3(M), 1.0, places=9)
            N = _mat3乘(M, _转置(M))
            identity = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
            self.assertTrue(_同矩阵3(N, identity))
        for i in range(12):
            for j in range(i + 1, 12):
                self.assertFalse(_同矩阵3(mats[i], mats[j]))

    def test_A4_封闭(self):
        mats = [M for M, _ in self.A4["矩阵"]]
        for A in mats:
            for B in mats:
                C = _mat3乘(A, B)
                self.assertTrue(any(_同矩阵3(C, M) for M in mats))

    def test_A4_轨道稳定子(self):
        self.assertEqual(len(self.A4["顶点轨道"]), 4)
        self.assertEqual(self.A4["顶点稳定子"], 3)
        self.assertEqual(4 * 3, 12)
        self.assertEqual(len(self.A4["棱轨道"]), 6)
        self.assertEqual(self.A4["棱稳定子"], 2)
        self.assertEqual(6 * 2, 12)

    def test_结构与期望(self):
        self.assertEqual(len(self.vm["左"]["步骤"]), 8)
        self.assertEqual(len(self.vm["右"]["步骤"]), 12)
        self.assertEqual(self.vm["过程"]["总步数"], 20)
        self.assertEqual(self.vm["左"]["等式"], "|G| = 8 = |轨道| 4 × |稳定子| 2")
        self.assertEqual(self.vm["右"]["等式"], "顶点 12 = 4 × 3　｜　棱 12 = 6 × 2")
        for k, v in self.scene["expected"].items():
            self.assertEqual(self.vm["核对"][k], v, k)
        self.assertEqual(self.vm["左"]["步骤"][0]["像"], [1.5, 0.0])
        self.assertEqual(sum(1 for s in self.vm["左"]["步骤"] if s["新像"]), 4)
        self.assertEqual(sum(1 for s in self.vm["右"]["步骤"] if s["新像"]), 4)

    def test_Burnside求和(self):
        def 求和(steps, kk):
            return sum(kk ** s["循环数"] for s in steps)
        for kk in (2, 3, 4):
            d4 = 求和(self.vm["左"]["步骤"], kk)
            a4 = 求和(self.vm["右"]["步骤"], kk)
            self.assertEqual(d4, kk ** 4 + 2 * kk ** 3 + 3 * kk ** 2 + 2 * kk)
            self.assertEqual(a4, kk ** 4 + 11 * kk ** 2)
            self.assertAlmostEqual(d4 / 8, (kk ** 4 + 2 * kk ** 3 + 3 * kk ** 2 + 2 * kk) / 8)
            self.assertAlmostEqual(a4 / 12, (kk ** 4 + 11 * kk ** 2) / 12)
        self.assertEqual(求和(self.vm["左"]["步骤"], 2), 48)
        self.assertEqual(求和(self.vm["右"]["步骤"], 2), 60)

    def test_页面控件(self):
        html = 渲染双画布(self.vm["左"], self.vm["右"], self.vm["过程"], 档位="精致")
        self.assertEqual(html.count('id="playBtn"'), 1)
        self.assertEqual(html.count('type="range"'), 2)
        self.assertEqual(html.count("<canvas"), 2)
        self.assertEqual(html.count('class="panel"'), 0)
        self.assertIn('id="themeBtn"', html)
        self.assertIn('id="leftSteps"', html)
        self.assertIn('id="rightSteps"', html)
        self.assertIn('id="kRange"', html)
        self.assertIn("Burnside", html)
        self.assertIn("左 8 步 / 右 12 步", html)
        self.assertIn("left:40", html)
        self.assertIn("第 0 / 20 步", html)


if __name__ == "__main__":
    unittest.main()
