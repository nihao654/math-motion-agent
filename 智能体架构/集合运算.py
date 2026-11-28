"""集合题的解析与计算。

目标：不是为每道题写一个模板，而是把“集合定义 + 集合表达式”
解析成通用的集合运算结果，再交给通用渲染器选图。

支持：
- 有限集合定义 A={1,2,3}
- 并集、交集、差集、对称差、补集
- 幂集 P(A)
- 笛卡尔积 A×B
- 子集/真子集/相等/不相交判断
- 关系 R={(a,1),(b,2)}
- 2/3 个集合的维恩图；其他情况退化为元素卡片
"""
from __future__ import annotations

import hashlib
import itertools
import re
from typing import Any


class 集合解析错误(ValueError):
    pass


集合名模式 = re.compile(r"([A-Za-z][A-Za-z0-9_]*)\s*=\s*\{([^{}]*)\}")
区间模式 = re.compile(
    r"([A-Za-z][A-Za-z0-9_]*)\s*=\s*([\[\(])\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*([\]\)])"
)
关系模式 = re.compile(r"([A-Za-z][A-Za-z0-9_]*)\s*=\s*\{((?:\s*\([^()]*\)\s*,?\s*)+)\}")
对子模式 = re.compile(r"\(\s*([^,()]+?)\s*,\s*([^,()]+?)\s*\)")

中文运算 = {
    "并集": "∪", "交集": "∩", "差集": "−", "对称差": "△",
    "补集": "^c", "余集": "^c", "幂集": "P", "笛卡尔积": "×",
    "直积": "×", "卡氏积": "×",
}

颜色表 = ["#3157a4", "#167c80", "#a96d13", "#7b4fa0", "#b0503c", "#24734f"]


def _规范元素(x: str) -> str:
    x = x.strip().strip('"').strip("'").strip("`")
    return x


def _拆分元素(text: str) -> list[str]:
    if not text.strip() or text.strip() in {"∅", "空集"}:
        return []
    parts = re.split(r"[,，、;；\s]+", text)
    return [_规范元素(x) for x in parts if _规范元素(x)]


def _元素排序(x: str):
    return (0, int(x)) if x.isdigit() else (1, x)


def _集合显示(values: set[str]) -> str:
    if not values:
        return "∅"
    return "{" + ", ".join(sorted(values, key=_元素排序)) + "}"


def _解析集合(text: str) -> tuple[dict[str, list[str]], dict[str, list[str]], dict[str, Any]]:
    """返回 集合定义、区间定义、关系定义。"""
    集合: dict[str, list[str]] = {}
    区间: dict[str, list[float]] = {}
    关系: dict[str, Any] = {}

    # 关系先解析，避免被普通集合定义吞掉
    for m in 关系模式.finditer(text):
        name = m.group(1)
        pairs = [[_规范元素(a), _规范元素(b)] for a, b in 对子模式.findall(m.group(2))]
        if pairs:
            关系[name] = pairs
            # 从文本中移除，避免后面重复解析
            text = text.replace(m.group(0), " ")

    for m in 区间模式.finditer(text):
        name = m.group(1)
        left, lo, hi, right = m.group(2), float(m.group(3)), float(m.group(4)), m.group(5)
        区间[name] = [lo, hi, 1 if left == "[" else 0, 1 if right == "]" else 0]
        text = text.replace(m.group(0), " ")

    for m in 集合名模式.finditer(text):
        name = m.group(1)
        if name in 关系:
            continue
        集合[name] = _拆分元素(m.group(2))

    return 集合, 区间, 关系


def _移除定义(text: str) -> str:
    text = 关系模式.sub(" ", text)
    text = 区间模式.sub(" ", text)
    text = 集合名模式.sub(" ", text)
    return text


# ---------------------------------------------------------------------------
# 表达式解析
# ---------------------------------------------------------------------------

_记号 = re.compile(r"P|\^c|'|[A-Za-z][A-Za-z0-9_]*|[∪∩−△×()]")


class _解析器:
    def __init__(self, 表达式: str, 集合: dict[str, set[str]], 全集: set[str]):
        self.记号 = _记号.findall(表达式)
        self.位置 = 0
        self.集合 = 集合
        self.全集 = 全集
        if not self.记号:
            raise 集合解析错误("没有可解析的集合表达式")

    def 当前(self) -> str | None:
        return self.记号[self.位置] if self.位置 < len(self.记号) else None

    def 取(self) -> str:
        token = self.当前()
        if token is None:
            raise 集合解析错误("表达式不完整")
        self.位置 += 1
        return token

    def 期望(self, token: str) -> None:
        if self.取() != token:
            raise 集合解析错误(f"期望 {token}")

    def 解析(self) -> tuple[str, Any]:
        value = self.解析并()
        if self.当前() is not None:
            raise 集合解析错误(f"表达式中有多余符号：{self.当前()}")
        return value

    def 解析并(self) -> tuple[str, Any]:
        kind, value = self.解析交()
        while self.当前() == "∪":
            self.取()
            kind2, value2 = self.解析交()
            self._要求集合(kind, kind2)
            value = value | value2
            kind = "set"
        return kind, value

    def 解析交(self) -> tuple[str, Any]:
        kind, value = self.解析差()
        while self.当前() == "∩":
            self.取()
            kind2, value2 = self.解析差()
            self._要求集合(kind, kind2)
            value = value & value2
            kind = "set"
        return kind, value

    def 解析差(self) -> tuple[str, Any]:
        kind, value = self.解析积()
        while self.当前() in {"−", "△"}:
            op = self.取()
            kind2, value2 = self.解析积()
            self._要求集合(kind, kind2)
            value = (value - value2) if op == "−" else (value ^ value2)
            kind = "set"
        return kind, value

    def 解析积(self) -> tuple[str, Any]:
        kind, value = self.解析一元()
        while self.当前() == "×":
            self.取()
            kind2, value2 = self.解析一元()
            self._要求集合(kind, kind2)
            value = {(a, b) for a in value for b in value2}
            kind = "product"
        return kind, value

    def 解析一元(self) -> tuple[str, Any]:
        if self.当前() == "P":
            self.取()
            self.期望("(")
            kind, value = self.解析并()
            self.期望(")")
            self._要求集合(kind, "set")
            subsets = set()
            items = sorted(value, key=_元素排序)
            for r in range(len(items) + 1):
                for combo in itertools.combinations(items, r):
                    subsets.add(frozenset(combo))
            return "power", subsets

        kind, value = self.解析基本()
        while self.当前() in {"^c", "'"}:
            self.取()
            self._要求集合(kind, "set")
            value = self.全集 - value
            kind = "set"
        return kind, value

    def 解析基本(self) -> tuple[str, Any]:
        token = self.取()
        if token == "(":
            kind, value = self.解析并()
            self.期望(")")
            return kind, value
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", token):
            raise 集合解析错误(f"无法识别的记号：{token}")
        if token not in self.集合:
            raise 集合解析错误(f"未定义的集合：{token}")
        return "set", set(self.集合[token])

    @staticmethod
    def _要求集合(kind: str, kind2: str) -> None:
        if kind != "set" or kind2 != "set":
            raise 集合解析错误("并/交/差/补只支持普通集合，不支持幂集或笛卡尔积直接参与")


def _计算表达式(表达式: str, 集合: dict[str, list[str]], 全集: list[str]) -> tuple[str, Any]:
    集合集 = {k: set(v) for k, v in 集合.items()}
    全 = set(全集) if 全集 else set().union(*集合集.values()) if 集合集 else set()
    return _解析器(表达式, 集合集, 全).解析()


def _结果转显示(kind: str, value: Any) -> tuple[Any, str]:
    if kind == "set":
        return sorted(value, key=_元素排序), _集合显示(value)
    if kind == "power":
        subsets = sorted(value, key=lambda s: (len(s), sorted(s, key=_元素排序)))
        display = [("∅" if not s else "{" + ", ".join(sorted(s, key=_元素排序)) + "}") for s in subsets]
        return display, "{" + ", ".join(display) + "}"
    if kind == "product":
        pairs = sorted(value, key=lambda p: (_元素排序(p[0]), _元素排序(p[1])))
        display = [f"({a}, {b})" for a, b in pairs]
        return [[a, b] for a, b in pairs], "{" + ", ".join(display) + "}"
    if kind == "truth":
        return bool(value), "真" if value else "假"
    return value, str(value)


def _推断运算(表达式: str) -> str:
    if "P" in 表达式:
        return "power"
    if "×" in 表达式:
        return "product"
    if "^c" in 表达式 or "'" in 表达式:
        return "complement"
    if "△" in 表达式:
        return "symmetric_difference"
    if "−" in 表达式:
        return "difference"
    if "∩" in 表达式:
        return "intersection"
    if "∪" in 表达式:
        return "union"
    return "summary"


def _规范化文本(text: str) -> str:
    text = text.replace("’", "'").replace("（", "(").replace("）", ")")
    # “A 和 B 的并集” → A∪B
    def 中文对(m):
        a, b, word = m.group(1), m.group(2), m.group(3)
        return f"{a}{中文运算[word]}{b}"
    text = re.sub(r"([A-Za-z][A-Za-z0-9_]*)\s*(?:和|与|、|,)\s*([A-Za-z][A-Za-z0-9_]*)\s*的?\s*(并集|交集|差集|对称差)", 中文对, text)
    # “A 的补集” → A^c
    text = re.sub(r"([A-Za-z][A-Za-z0-9_]*)\s*的?\s*(补集|余集)", r"\1^c", text)
    # “P(A)”保留；其他中文词替换
    for word, op in 中文运算.items():
        text = text.replace(word, op)
    return text


def _提取表达式(text: str, 集合名: set[str]) -> str:
    工作 = _移除定义(text)
    工作 = _规范化文本(工作)
    # 去掉表达式里的空格，否则 “A^c ∪ B^c” 会被切成两个候选
    工作 = re.sub(r"\s+", "", 工作)

    # 优先找包含运算符/P 的最长连续表达式
    候选: list[str] = []
    当前 = []
    for ch in 工作:
        if re.match(r"[A-Za-z0-9_∪∩−△×()P^c']", ch):
            当前.append(ch)
        else:
            if 当前:
                候选.append("".join(当前))
                当前 = []
    if 当前:
        候选.append("".join(当前))

    for expr in sorted(候选, key=len, reverse=True):
        tokens = _记号.findall(expr)
        names = [t for t in tokens if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", t)]
        if not names or any(n not in 集合名 for n in names):
            continue
        if any(t in {"∪", "∩", "−", "△", "×", "P", "^c", "'"} for t in tokens):
            return expr
    return ""


def _判断关系(text: str, 集合: dict[str, list[str]]) -> tuple[str, bool] | None:
    text = text.replace("⊊", "⊂")
    m = re.search(r"([A-Za-z][A-Za-z0-9_]*)\s*(⊆|⊂|⊄)\s*([A-Za-z][A-Za-z0-9_]*)", text)
    if m:
        a, op, b = m.group(1), m.group(2), m.group(3)
        if a not in 集合 or b not in 集合:
            return None
        A, B = set(集合[a]), set(集合[b])
        if op == "⊆":
            return f"{a}⊆{b}", A <= B
        if op == "⊄":
            return f"{a}⊄{b}", not (A <= B)
        return f"{a}⊂{b}", A < B
    m = re.search(r"([A-Za-z][A-Za-z0-9_]*)\s*是\s*([A-Za-z][A-Za-z0-9_]*)\s*的子集", text)
    if m:
        a, b = m.group(1), m.group(2)
        if a in 集合 and b in 集合:
            return f"{a}⊆{b}", set(集合[a]) <= set(集合[b])
    return None


def 解析请求(text: str) -> dict[str, Any]:
    if not text or not text.strip():
        raise 集合解析错误("请求为空")

    集合, 区间, 关系 = _解析集合(text)
    if not 集合 and not 区间 and not 关系:
        raise 集合解析错误(
            "没有识别到集合定义。请使用类似 A={1,2,3}, B={2,3,4} 的写法，"
            "并说明要求的是交集、并集、补集、幂集、笛卡尔积或关系。"
        )

    全集 = 集合.pop("U", None)
    if 全集 is None:
        # 如果显式写了全集 U，也可能被当作普通集合；这里保留无 U 的情况
        全集 = []

    集合集 = {k: set(v) for k, v in 集合.items()}
    全 = set(全集) if 全集 else (set().union(*集合集.values()) if 集合集 else set())
    全集列表 = sorted(全, key=_元素排序)

    # 关系题
    if 关系:
        name, pairs = next(iter(关系.items()))
        first = {a for a, _ in pairs}
        second = {b for _, b in pairs}
        # 优先找包含这些元素的集合
        来源 = next((k for k, v in 集合.items() if first <= set(v)), None)
        目标 = next((k for k, v in 集合.items() if second <= set(v) and k != 来源), None)
        if 来源 is None or 目标 is None:
            # 关系里直接写出的元素也建立集合
            if 来源 is None:
                集合["A"] = sorted(first, key=_元素排序)
                来源 = "A"
            if 目标 is None:
                集合["B"] = sorted(second, key=_元素排序)
                目标 = "B"
        全 = set().union(*(set(v) for v in 集合.values()))
        全集列表 = sorted(全, key=_元素排序)
        expression = f"{name} ⊆ {来源}×{目标}"
        display = [f"({a}, {b})" for a, b in pairs]
        steps = [
            {"title": "写出关系", "body": f"{name} = {{{', '.join(display)}}}"},
            {"title": "检查笛卡尔积", "body": f"{name} 的每一对都属于 {来源}×{目标}。"},
            {"title": "画关系图", "body": "左边是定义域元素，右边是值域元素，有向边表示关系。"},
        ]
        checks = [
            {"name": "关系对属于笛卡尔积", "value": f"|{name}|={len(pairs)}",
             "status": "已核验"} if all(a in 集合[来源] and b in 集合[目标] for a, b in pairs)
            else {"name": "关系对属于笛卡尔积", "value": "存在越界对", "status": "失败"}
        ]
        集合列表 = [
            {"name": k, "elements": v, "color": 颜色表[i % len(颜色表)]}
            for i, (k, v) in enumerate(集合.items())
        ]
        return {
            "sets": 集合列表,
            "universe": 全集列表,
            "expression": expression,
            "operation": "relation",
            "result": [[a, b] for a, b in pairs],
            "result_display": "{" + ", ".join(display) + "}",
            "result_type": "relation",
            "diagram": "relation",
            "relation": [[a, b] for a, b in pairs],
            "from_set": 来源,
            "to_set": 目标,
            "checks": checks,
            "steps": steps,
            "output_slug": f"关系_{name}",
        }

    # 等式 / 子集 / 不相交判断
    工作 = _移除定义(text)
    子集判断 = _判断关系(text, 集合)
    if 子集判断 is not None:
        expression, truth = 子集判断
        steps = [
            {"title": "写出集合", "body": "；".join(f"{k}={_集合显示(set(v))}" for k, v in 集合.items())},
            {"title": "判断包含关系", "body": expression},
            {"title": "结论", "body": "真" if truth else "假"},
        ]
        return {
            "sets": [{"name": k, "elements": v, "color": 颜色表[i % len(颜色表)]}
                     for i, (k, v) in enumerate(集合.items())],
            "universe": 全集列表,
            "expression": expression,
            "operation": "subset",
            "result": truth,
            "result_display": "真" if truth else "假",
            "result_type": "truth",
            "diagram": "venn" if len(集合) <= 3 else "elements",
            "checks": [{"name": "包含关系", "value": expression, "status": "已核验"}],
            "steps": steps,
            "output_slug": f"子集_{expression.replace('⊆', '_').replace('⊂', '_')}",
        }

    # 不相交判断：A∩B=∅ / A∩B=空集
    if "=" in 工作 and ("∅" in 工作 or "空集" in 工作):
        left, right = 工作.split("=", 1)
        if "∅" in right or "空集" in right:
            left_expr = _提取表达式(left, set(集合))
            if left_expr:
                try:
                    kind, value = _计算表达式(left_expr, 集合, 全集列表)
                except Exception:
                    kind, value = "", None
                if kind == "set":
                    truth = len(value) == 0
                    expression = f"{left_expr}=∅"
                    steps = [
                        {"title": "写出集合", "body": "；".join(f"{k}={_集合显示(set(v))}" for k, v in 集合.items())},
                        {"title": "计算左边", "body": f"{left_expr} = {_集合显示(value)}"},
                        {"title": "与空集比较", "body": "相等" if truth else "不相等"},
                    ]
                    return {
                        "sets": [{"name": k, "elements": v, "color": 颜色表[i % len(颜色表)]}
                                 for i, (k, v) in enumerate(集合.items())],
                        "universe": 全集列表,
                        "expression": expression,
                        "operation": "disjoint",
                        "result": truth,
                        "result_display": "真" if truth else "假",
                        "result_type": "truth",
                        "diagram": "venn" if len(集合) <= 3 else "elements",
                        "checks": [{"name": "不相交判断", "value": expression, "status": "已核验"}],
                        "steps": steps,
                        "output_slug": "不相交",
                    }

    # 验证两个表达式相等（如 De Morgan）
    if "=" in 工作 and ("验证" in text or "德摩根" in text or "De Morgan" in text):
        left, right = 工作.split("=", 1)
        # 去掉“验证”等提示词
        left = re.sub(r"验证|证明|判断|是否", " ", left)
        right = re.sub(r"验证|证明|判断|是否", " ", right)
        left_expr = _提取表达式(left, set(集合))
        right_expr = _提取表达式(right, set(集合))
        if left_expr and right_expr:
            kind1, val1 = _计算表达式(left_expr, 集合, 全集列表)
            kind2, val2 = _计算表达式(right_expr, 集合, 全集列表)
            truth = val1 == val2
            expression = f"{left_expr} = {right_expr}"
            steps = [
                {"title": "分别计算两边", "body": f"左边 {left_expr}；右边 {right_expr}"},
                {"title": "比较结果", "body": "两边相等" if truth else "两边不相等"},
            ]
            return {
                "sets": [{"name": k, "elements": v, "color": 颜色表[i % len(颜色表)]}
                         for i, (k, v) in enumerate(集合.items())],
                "universe": 全集列表,
                "expression": expression,
                "operation": "equality",
                "result": truth,
                "result_display": "真" if truth else "假",
                "result_type": "truth",
                "diagram": "elements",
                "checks": [{"name": "等式验证", "value": expression, "status": "已核验"}],
                "steps": steps,
                "output_slug": "集合等式",
            }

    # 普通表达式
    expression = _提取表达式(text, set(集合))
    if not expression:
        # 根据中文运算词推断
        工作规范 = _规范化文本(工作)
        names = list(集合.keys())
        op = next((v for k, v in 中文运算.items() if k in text), "")
        if "幂集" in text and names:
            expression = f"P({names[0]})"
        elif "笛卡尔积" in text or "直积" in text or "卡氏积" in text:
            if len(names) >= 2:
                expression = f"{names[0]}×{names[1]}"
        elif "补集" in text or "余集" in text:
            if names:
                expression = f"{names[0]}^c"
        elif "交集" in text:
            expression = "∩".join(names)
        elif "并集" in text:
            expression = "∪".join(names)
        elif "差集" in text and len(names) >= 2:
            expression = f"{names[0]}−{names[1]}"
        elif "对称差" in text and len(names) >= 2:
            expression = f"{names[0]}△{names[1]}"
        elif len(names) >= 2:
            # 没有明确运算：默认展示并集（同时把两个集合都画出来）
            expression = "∪".join(names)
        elif names:
            expression = names[0]

    if not expression:
        raise 集合解析错误("没有识别到集合运算。请写出 A∩B、A∪B、A−B、A^c、P(A) 或 A×B。")

    kind, value = _计算表达式(expression, 集合, 全集列表)
    result, display = _结果转显示(kind, value)
    operation = _推断运算(expression)

    # 图示选择
    if kind == "power":
        diagram = "lattice"
    elif kind == "product":
        diagram = "product"
    elif kind == "set" and len(集合) <= 3 and operation in {
        "union", "intersection", "difference", "complement", "symmetric_difference"
    }:
        diagram = "venn"
    else:
        diagram = "elements"

    # 核对包含/不相交声明
    checks = []
    for k, v in 集合.items():
        checks.append({"name": f"|{k}|", "value": len(v),
                       "status": "已核验"})
    checks.append({"name": "结果基数", "value": len(value) if hasattr(value, "__len__") else value,
                   "status": "已核验"})
    if "子集" in text and len(集合) >= 2:
        a, b = list(集合)[:2]
        truth = set(集合[a]) <= set(集合[b])
        checks.append({"name": f"{a}⊆{b}", "value": truth, "status": "已核验"})
    if "不相交" in text and len(集合) >= 2:
        a, b = list(集合)[:2]
        truth = set(集合[a]).isdisjoint(set(集合[b]))
        checks.append({"name": f"{a}∩{b}=∅", "value": truth, "status": "已核验"})

    steps = [
        {"title": "写出集合",
         "body": "；".join(f"{k}={_集合显示(set(v))}" for k, v in 集合.items())},
        {"title": "执行集合运算", "body": expression},
        {"title": "得到结果", "body": display},
    ]
    if operation == "power":
        steps.append({"title": "幂集", "body": f"P({expression[2:-1]}) 一共有 {len(value)} 个子集。"})
    if operation == "product":
        steps.append({"title": "笛卡尔积", "body": f"结果有 {len(value)} 个有序对。"})

    集合列表 = [
        {"name": k, "elements": v, "color": 颜色表[i % len(颜色表)]}
        for i, (k, v) in enumerate(集合.items())
    ]
    return {
        "sets": 集合列表,
        "universe": 全集列表,
        "expression": expression,
        "operation": operation,
        "result": result,
        "result_display": display,
        "result_type": kind,
        "diagram": diagram,
        "checks": checks,
        "steps": steps,
        "base_set": expression[2:-1] if operation == "power" else "",
        "output_slug": f"集合_{operation}_{hashlib.sha1(expression.encode('utf-8')).hexdigest()[:6]}",
    }
