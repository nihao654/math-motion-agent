import json
import tempfile
import unittest
from pathlib import Path

from 智能体主循环 import 看见变换智能体
from 技能注册表 import 不支持请求
from 模型客户端 import 模拟模型


class 智能体闭环测试(unittest.TestCase):
    def setUp(self):
        self.临时 = tempfile.TemporaryDirectory()
        self.输出 = Path(self.临时.name)
        self.智能体 = 看见变换智能体(模型=模拟模型(), 输出目录=self.输出)

    def tearDown(self):
        self.临时.cleanup()

    def test_三个技能都能闭环输出(self):
        请求列表 = [
            "把矩阵 [[1.4,0.8],[0.2,1.1]] 画出来",
            "画出 Möbius 带，用暗色背景",
            "证明螺旋面与悬链面等距，用亮色背景",
        ]
        结果列表 = [self.智能体.运行(x) for x in 请求列表]

        self.assertEqual(结果列表[0].技能编号, "线性变换")
        self.assertEqual(结果列表[0].核验.总体状态, "已核验")
        self.assertEqual(结果列表[1].技能编号, "拓扑曲面")
        self.assertEqual(结果列表[1].核验.总体状态, "已核验")
        self.assertEqual(结果列表[2].技能编号, "微分几何")
        self.assertIn(结果列表[2].核验.总体状态, {"已核验", "数值核验"})

        for result in 结果列表:
            self.assertTrue(Path(result.网页路径).exists())
            self.assertTrue(Path(result.场景路径).exists())
            self.assertTrue(result.网页路径.endswith(".html"))
            self.assertTrue(result.场景路径.endswith(".json"))

        topology_html = Path(结果列表[1].网页路径).read_text(encoding="utf-8")
        self.assertIn("themeToggle", topology_html)
        self.assertNotIn('data-mode="简略"', topology_html)
        diffgeom_html = Path(结果列表[2].网页路径).read_text(encoding="utf-8")
        self.assertIn("构造单参数曲面族", diffgeom_html)
        self.assertNotIn('data-mode="简略"', diffgeom_html)


    def test_通用集合题闭环输出(self):
        请求列表 = [
            "A={1,2,3}, B={2,3,4}，求 A∩B",
            "A={1,2,3}，求幂集 P(A)",
            "A={a,b}, B={1,2}，求 A×B",
            "A={1,2,3}, B={a,b}，R={(1,a),(2,b)}，画出关系图",
            "U={1,2,3,4}, A={1,2}, B={2,3}，验证 (A∩B)^c = A^c ∪ B^c",
        ]
        结果列表 = [self.智能体.运行(x) for x in 请求列表]
        for result in 结果列表:
            self.assertEqual(result.技能编号, "集合可视化")
            self.assertEqual(result.核验.总体状态, "已核验")
            self.assertTrue(Path(result.网页路径).exists())
            self.assertTrue(Path(result.场景路径).exists())
        # 不同题型应该生成不同文件名的输出
        网页名 = {Path(x.网页路径).name for x in 结果列表}
        self.assertGreaterEqual(len(网页名), 5)

    def test_轨迹包含关键步骤(self):
        结果 = self.智能体.运行("画出 Möbius 带")
        动作 = [x.动作 for x in 结果.轨迹]
        for expected in ("选择技能", "抽取并校验参数", "写入 HTML 与场景 JSON"):
            self.assertIn(expected, 动作)
        self.assertGreaterEqual(len(结果.轨迹), 4)

    def test_不支持请求明确拒绝(self):
        with self.assertRaises(不支持请求):
            self.智能体.运行("请给我画一只猫")

    def test_运行记录可读(self):
        self.智能体.运行("把矩阵 [[1.4,0.8],[0.2,1.1]] 画出来")
        self.智能体.运行("画出 Möbius 带")
        记录 = json.loads((self.输出 / "运行记录.json").read_text(encoding="utf-8"))
        self.assertIn("运行", 记录)
        self.assertEqual(len(记录["运行"]), 2)
        self.assertEqual(记录["运行"][0]["结果"]["技能编号"], "线性变换")


if __name__ == "__main__":
    unittest.main()
