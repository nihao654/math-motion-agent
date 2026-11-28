import unittest

from 技能_集合可视化 import 构建场景, 渲染, 核验
from 场景协议 import 校验场景
from 集合运算 import 解析请求, 集合解析错误


class 集合解析测试(unittest.TestCase):
    def test_交集并集补集差集(self):
        用例 = [
            ("A={1,2,3}, B={2,3,4}，求 A∩B", ["2", "3"], "intersection", "venn"),
            ("A={1,2,3}, B={2,3,4}，求 A∪B", ["1", "2", "3", "4"], "union", "venn"),
            ("U={1,2,3,4,5}, A={1,2}，求 A 的补集", ["3", "4", "5"], "complement", "venn"),
            ("A={1,2,3}, B={2,3,4}，求 A−B", ["1"], "difference", "venn"),
            ("A={1,2,3}, B={2,3,4}，求 A△B", ["1", "4"], "symmetric_difference", "venn"),
            ("A={1,2,3}, B={2,3,4}，求 A 和 B 的并集", ["1", "2", "3", "4"], "union", "venn"),
            ("A={1,2}, B={2,3}, C={3,4}，求 (A∪B)∩C", ["3"], "intersection", "venn"),
        ]
        for text, expected, op, diagram in 用例:
            p = 解析请求(text)
            self.assertEqual(p["operation"], op, text)
            self.assertEqual(p["diagram"], diagram, text)
            self.assertEqual(set(p["result"]), set(expected), text)

    def test_幂集(self):
        p = 解析请求("A={1,2,3}，求幂集 P(A)")
        self.assertEqual(p["result_type"], "power")
        self.assertEqual(p["diagram"], "lattice")
        self.assertEqual(len(p["result"]), 8)
        self.assertEqual(p["base_set"], "A")

    def test_笛卡尔积(self):
        p = 解析请求("A={a,b}, B={1,2}，求 A×B")
        self.assertEqual(p["result_type"], "product")
        self.assertEqual(p["diagram"], "product")
        self.assertEqual(len(p["result"]), 4)

    def test_关系(self):
        p = 解析请求("A={1,2,3}, B={a,b}，R={(1,a),(2,b)}，画出关系图")
        self.assertEqual(p["operation"], "relation")
        self.assertEqual(p["diagram"], "relation")
        self.assertEqual(len(p["relation"]), 2)

    def test_子集和德摩根(self):
        p = 解析请求("A={1,2,3}, B={1,2}，判断 A⊆B")
        self.assertEqual(p["result_type"], "truth")
        self.assertFalse(p["result"])
        p2 = 解析请求("U={1,2,3,4}, A={1,2}, B={2,3}，验证 (A∩B)^c = A^c ∪ B^c")
        self.assertEqual(p2["result_type"], "truth")
        self.assertTrue(p2["result"])
        p3 = 解析请求("A={1,2}, B={3,4}，判断 A∩B=∅")
        self.assertEqual(p3["result_type"], "truth")
        self.assertTrue(p3["result"])

    def test_无集合定义时报错(self):
        with self.assertRaises(集合解析错误):
            解析请求("请给我画一只猫")


class 集合场景测试(unittest.TestCase):
    def _场景(self, text):
        return 构建场景(解析请求(text))

    def test_所有类型协议通过并核验(self):
        文本 = [
            "A={1,2,3}, B={2,3,4}，求 A∩B",
            "A={1,2,3}，求幂集 P(A)",
            "A={a,b}, B={1,2}，求 A×B",
            "A={1,2,3}, B={a,b}，R={(1,a),(2,b)}，画出关系图",
            "U={1,2,3,4}, A={1,2}, B={2,3}，验证 (A∩B)^c = A^c ∪ B^c",
        ]
        for text in 文本:
            scene = self._场景(text)
            self.assertEqual(校验场景(scene), [], text)
            report = 核验(scene)
            self.assertEqual(report.总体状态, "已核验", text)

    def test_Venn渲染(self):
        html = 渲染(self._场景("A={1,2,3}, B={2,3,4}，求 A∩B"))
        self.assertIn("const SCENE =", html)
        self.assertIn("themeToggle", html)
        self.assertIn("维恩图", html)
        self.assertNotIn("__SCENE_JSON__", html)

    def test_幂集和关系渲染(self):
        power = 渲染(self._场景("A={1,2,3}，求幂集 P(A)"))
        self.assertIn("幂集格", power)
        relation = 渲染(self._场景("A={1,2,3}, B={a,b}，R={(1,a),(2,b)}"))
        self.assertIn("关系图", relation)


if __name__ == "__main__":
    unittest.main()
