"""集合场景的独立核验。

从 Scene JSON 里的集合定义和表达式重新算一遍，再和场景声明对比。
"""
from __future__ import annotations

from typing import Any

import 集合运算
from 数据模型 import 核验报告, 核验项
from 配置 import 状态_已核验, 状态_失败


def _集合字典(scene: dict[str, Any]) -> dict[str, list[str]]:
    return {s["name"]: list(s.get("elements", [])) for s in scene.get("sets", [])}


def 核验(scene: dict[str, Any]) -> 核验报告:
    report = 核验报告()
    集合 = _集合字典(scene)
    全集 = list(scene.get("universe", []))
    表达式 = scene.get("expression", "")
    结果类型 = scene.get("result_type", "set")
    声明结果 = scene.get("result")

    if not 集合:
        report.项目.append(核验项("集合定义", "至少一个集合", None, 状态_失败, "没有集合"))
        return report

    for name, values in 集合.items():
        report.项目.append(核验项(
            f"集合 {name} 基数",
            f"|{name}|",
            len(values),
            状态_已核验,
            "元素已去重前的显示列表；集合语义按唯一元素计算",
        ))
        if len(values) != len(set(values)):
            report.项目.append(核验项(
                f"集合 {name} 唯一性",
                "元素不重复",
                len(set(values)),
                状态_失败,
                "集合定义里有重复元素",
            ))

    # 关系题单独核验
    if 结果类型 == "relation" or scene.get("operation") == "relation":
        pairs = [tuple(p) for p in scene.get("relation", [])]
        from_set = scene.get("from_set")
        to_set = scene.get("to_set")
        ok = all(a in 集合.get(from_set, []) and b in 集合.get(to_set, []) for a, b in pairs)
        report.项目.append(核验项(
            "关系对属于笛卡尔积",
            f"R ⊆ {from_set}×{to_set}",
            len(pairs),
            状态_已核验 if ok else 状态_失败,
            f"共 {len(pairs)} 个有序对",
        ))
        return report

    # 子集 / 等式 / 不相交等真值题
    if 结果类型 == "truth":
        truth = None
        note = ""
        text = 表达式.replace(" ", "")
        if "⊆" in text or "⊂" in text or "⊄" in text:
            for op in ("⊆", "⊂", "⊄"):
                if op in text:
                    a, b = text.split(op, 1)
                    a = a.strip("()")
                    b = b.strip("()")
                    if a in 集合 and b in 集合:
                        if op == "⊆":
                            truth = set(集合[a]) <= set(集合[b])
                        elif op == "⊂":
                            truth = set(集合[a]) < set(集合[b])
                        else:
                            truth = not (set(集合[a]) <= set(集合[b]))
                        note = f"{a}{op}{b}"
                    break
        elif "=" in text:
            left, right = text.split("=", 1)
            try:
                k1, v1 = 集合运算._计算表达式(left, 集合, 全集)
                k2, v2 = 集合运算._计算表达式(right, 集合, 全集)
                truth = v1 == v2
                note = f"{left} = {right}"
            except Exception as exc:
                note = f"等式复算失败：{exc}"
        if truth is None:
            report.项目.append(核验项("真值复算", 表达式, 声明结果, 状态_失败, note or "无法复算"))
        else:
            report.项目.append(核验项(
                "真值复算",
                note or 表达式,
                truth,
                状态_已核验 if truth == 声明结果 else 状态_失败,
                f"声明={声明结果}，复算={truth}",
            ))
        return report

    # 普通集合表达式
    try:
        kind, value = 集合运算._计算表达式(表达式, 集合, 全集)
    except Exception as exc:
        report.项目.append(核验项("表达式复算", 表达式, None, 状态_失败, str(exc)))
        return report

    if kind == "set":
        actual = set(value)
        declared = set(声明结果 or [])
        ok = actual == declared
        report.项目.append(核验项(
            "结果一致性",
            表达式,
            sorted(actual, key=集合运算._元素排序),
            状态_已核验 if ok else 状态_失败,
            f"复算={集合运算._集合显示(actual)}，声明={集合运算._集合显示(declared)}",
        ))
    elif kind == "power":
        ok = len(value) == len(声明结果 or []) and len(value) == 2 ** len(集合.get(scene.get("base_set", ""), []))
        report.项目.append(核验项(
            "幂集大小",
            "|P(A)|=2^|A|",
            len(value),
            状态_已核验 if ok else 状态_失败,
            f"复算 {len(value)} 个子集",
        ))
    elif kind == "product":
        actual = set(value)
        declared = {tuple(x) for x in (声明结果 or [])}
        ok = actual == declared
        report.项目.append(核验项(
            "笛卡尔积一致性",
            "|A×B|=|A|·|B|",
            len(actual),
            状态_已核验 if ok else 状态_失败,
            f"复算 {len(actual)} 对",
        ))
    else:
        report.项目.append(核验项("结果类型", "set/power/product/truth",
                                   kind, 状态_失败, "未预期的结果类型"))
    return report
