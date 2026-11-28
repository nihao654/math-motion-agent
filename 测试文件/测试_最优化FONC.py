import math
import unittest

import 最优化几何 as 几何
from 技能_最优化FONC import 抽取参数, 构建场景, 核验, 渲染
from 场景协议 import 校验场景


class FONC测试(unittest.TestCase):
    def setUp(self):
        self.参数 = 抽取参数("用最优化一阶必要条件 FONC 解释边界点 x1、x2，暗色背景")
        self.场景 = 构建场景(self.参数)
        self.a = self.场景["region"]["a"]
        self.b = self.场景["region"]["b"]
        self.α = self.场景["objective"]["alpha"]
        self.β = self.场景["objective"]["beta"]
        self.x1 = self.场景["points"][0]
        self.x2 = self.场景["points"][1]

    def test_默认位置_x1不满足_x2满足(self):
        self.assertFalse(self.x1["fonc"])
        self.assertTrue(self.x2["fonc"])
        self.assertLess(self.x1["dot_d"], 0)
        self.assertTrue(self.x1["d_feasible"])
        self.assertAlmostEqual(self.x2["min_dot"], 0.0, places=7)

    def test_x2梯度沿内法向且等高线相切(self):
        self.assertAlmostEqual(self.x2["g_tangent"], 0.0, places=9)
        self.assertLess(self.x2["g_dot_out"], 0)
        self.assertAlmostEqual(self.x2["tangency_cross"], 0.0, places=9)
        self.assertGreater(self.x2["min_dot"], -1e-7)

    def test_x1存在严格可行下降方向(self):
        p = 几何.点分析(
            self.a, self.b, self.α, self.β,
            math.radians(self.x1["theta_deg"]), math.radians(self.x1["psi_deg"]),
        )
        self.assertLess(几何.内积(p["normal_out"], p["d"]), 0)
        self.assertLess(p["dot_d"], 0)
        self.assertLess(p["min_dot"], -0.1)

    def test_把x2拖离切点则FONC失效(self):
        # 保持 α、β 不变，仅把角度改到 -40°：切向分量出现，全锥最小内积为负
        p = 几何.点分析(
            self.a, self.b, self.α, self.β,
            math.radians(-40.0), 0.0,
        )
        self.assertFalse(p["fonc"])
        self.assertLess(p["min_dot"], -0.1)
        self.assertGreater(abs(p["g_tangent"]), 0.1)

    def test_协议与独立核验(self):
        self.assertEqual(校验场景(self.场景), [])
        report = 核验(self.场景)
        self.assertEqual(report.总体状态, "已核验")

    def test_渲染是单文件交互页(self):
        html = 渲染(self.场景)
        self.assertIn('id="scene"', html)
        self.assertIn('id="band"', html)
        self.assertIn("扫描可行方向", html)
        self.assertNotIn("__SCENE_JSON__", html)
        self.assertNotIn("__PAGE_TITLE__", html)


if __name__ == "__main__":
    unittest.main()
