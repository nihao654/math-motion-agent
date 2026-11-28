"""视图模型：把任意场景压平成一份“图元列表”，供通用绘制引擎使用。

三层架构的中间层：
    场景 JSON（数学语义） → 视图模型（图元） → 通用引擎（只认识图元）

本模块只做数据结构定义与校验，不绘制、不计算数学。
"""
from __future__ import annotations

import math
from typing import Any


图元类型 = {
    "网格", "坐标轴", "曲线", "等高线", "散点", "箭头",
    "直角标记", "多边形", "文字标注", "色带",
}

# 给“上下文包”和文档共用的字段说明；新增图元时两处一起改。
图元字段说明: dict[str, str] = {
    "网格": "无字段；由 坐标.网格 自动生成",
    "坐标轴": "无字段；由 坐标 自动生成",
    "曲线": "数据:[[x,y],...] 样式{色,宽,虚线,填充} 出现{起,止} 渐进:bool",
    "等高线": "层级:[{点,色,宽,虚线,透明度,标签}] 样式{色,宽}",
    "散点": "点:[{x,y,标签,色,半径}] 样式{色}",
    "箭头": "起点:[x,y] 终点:[x,y] 样式{色,宽,头}",
    "直角标记": "顶点:[x,y] 边1:[dx,dy] 边2:[dx,dy] 样式{色}",
    "多边形": "顶点:[[x,y],...] 样式{填充,描边,色,宽,虚线,闭合}",
    "文字标注": "位置:[x,y] 内容:str 样式{色,大小,对齐,粗}",
    "色带": "带:[{点:[[x,y],...],色}] 样式",
}


def _有限数(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _点(p: Any, 名称: str, 错误: list[str]) -> bool:
    if not (isinstance(p, (list, tuple)) and len(p) == 2 and _有限数(p[0]) and _有限数(p[1])):
        错误.append(f"{名称} 必须是 [x, y] 两个有限数字")
        return False
    return True


def _点列(ps: Any, 名称: str, 错误: list[str], 最少: int = 1) -> bool:
    if not isinstance(ps, (list, tuple)) or len(ps) < 最少:
        错误.append(f"{名称} 至少需要 {最少} 个点")
        return False
    ok = True
    for i, p in enumerate(ps):
        ok = _点(p, f"{名称}[{i}]", 错误) and ok
    return ok


def _扫描数值(x: Any, 路径: str, 错误: list[str]) -> None:
    """递归检查所有数字，拒绝 NaN / Infinity。"""
    if isinstance(x, bool):
        return
    if isinstance(x, (int, float)):
        if not math.isfinite(float(x)):
            错误.append(f"{路径} 含有 NaN 或 Infinity")
        return
    if isinstance(x, dict):
        for k, v in x.items():
            _扫描数值(v, f"{路径}.{k}", 错误)
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            _扫描数值(v, f"{路径}[{i}]", 错误)


def _校验出现(元: dict, 前缀: str, 错误: list[str]) -> None:
    出现 = 元.get("出现")
    if 出现 is None:
        return
    if not isinstance(出现, dict):
        错误.append(f"{前缀}.出现 必须是对象")
        return
    起, 止 = 出现.get("起", 0.0), 出现.get("止", 1.0)
    if not (_有限数(起) and _有限数(止)):
        错误.append(f"{前缀}.出现.起/止 必须是有限数字")
        return
    if not (0 <= float(起) <= 1 and 0 <= float(止) <= 1):
        错误.append(f"{前缀}.出现 必须在 [0, 1] 内")
    if float(起) > float(止):
        错误.append(f"{前缀}.出现 必须满足 起 <= 止")
    if "渐进" in 元 and not isinstance(元["渐进"], bool):
        错误.append(f"{前缀}.渐进 必须是布尔值")


def _校验过程(vm: dict, 错误: list[str]) -> None:
    过程 = vm.get("过程")
    if 过程 is None:
        return
    if not isinstance(过程, dict):
        错误.append("过程 必须是对象或 null")
        return
    总步数 = 过程.get("总步数")
    if isinstance(总步数, bool) or not isinstance(总步数, int) or 总步数 <= 0:
        错误.append("过程.总步数 必须是正整数")
    if 过程.get("模式") not in {"步进", "连续"}:
        错误.append('过程.模式 只能是 "步进" 或 "连续"')
    for 键 in ("标签", "末标签"):
        if not isinstance(过程.get(键), str):
            错误.append(f"过程.{键} 必须是字符串")


def _校验图元(图元: dict, 序号: int, 错误: list[str]) -> None:
    前缀 = f"图元[{序号}]"
    _校验出现(图元, 前缀, 错误)
    类型 = 图元.get("类型")
    if 类型 not in 图元类型:
        错误.append(f"{前缀}.类型 未知：{类型!r}")
        return
    if 类型 == "曲线":
        _点列(图元.get("数据"), f"{前缀}.数据", 错误, 2)
    elif 类型 == "等高线":
        层级 = 图元.get("层级")
        if not isinstance(层级, list) or not 层级:
            错误.append(f"{前缀}.层级 必须是非空数组")
            return
        for i, 层 in enumerate(层级):
            if not isinstance(层, dict):
                错误.append(f"{前缀}.层级[{i}] 必须是对象")
                continue
            _点列(层.get("点"), f"{前缀}.层级[{i}].点", 错误, 2)
    elif 类型 == "散点":
        点 = 图元.get("点")
        if not isinstance(点, list) or not 点:
            错误.append(f"{前缀}.点 必须是非空数组")
            return
        for i, p in enumerate(点):
            if not isinstance(p, dict):
                错误.append(f"{前缀}.点[{i}] 必须是对象")
                continue
            _点([p.get("x"), p.get("y")], f"{前缀}.点[{i}]", 错误)
    elif 类型 == "箭头":
        _点(图元.get("起点"), f"{前缀}.起点", 错误)
        _点(图元.get("终点"), f"{前缀}.终点", 错误)
    elif 类型 == "直角标记":
        _点(图元.get("顶点"), f"{前缀}.顶点", 错误)
        _点(图元.get("边1"), f"{前缀}.边1", 错误)
        _点(图元.get("边2"), f"{前缀}.边2", 错误)
    elif 类型 == "多边形":
        _点列(图元.get("顶点"), f"{前缀}.顶点", 错误, 3)
    elif 类型 == "文字标注":
        _点(图元.get("位置"), f"{前缀}.位置", 错误)
        if not isinstance(图元.get("内容"), str):
            错误.append(f"{前缀}.内容 必须是字符串")
    elif 类型 == "色带":
        带 = 图元.get("带")
        if not isinstance(带, list) or not 带:
            错误.append(f"{前缀}.带 必须是非空数组")
            return
        for i, 条 in enumerate(带):
            if not isinstance(条, dict):
                错误.append(f"{前缀}.带[{i}] 必须是对象")
                continue
            _点列(条.get("点"), f"{前缀}.带[{i}].点", 错误, 3)


def 校验视图模型(vm: dict) -> list[str]:
    """返回错误列表，空列表表示合法。"""
    错误: list[str] = []
    if not isinstance(vm, dict):
        return ["视图模型必须是对象"]
    if vm.get("type") != "view_model":
        错误.append('type 必须是 "view_model"')
    if not isinstance(vm.get("title"), str):
        错误.append("title 必须是字符串")

    画布 = vm.get("canvas")
    if not isinstance(画布, dict):
        错误.append("canvas 必须是对象")
    else:
        for 键 in ("宽", "高"):
            if not _有限数(画布.get(键)) or float(画布[键]) <= 0:
                错误.append(f"canvas.{键} 必须是正数")

    坐标 = vm.get("坐标")
    if not isinstance(坐标, dict):
        错误.append("坐标 必须是对象")
    else:
        for 键 in ("x", "y"):
            范围 = 坐标.get(键)
            if not (isinstance(范围, (list, tuple)) and len(范围) == 2):
                错误.append(f"坐标.{键} 必须是 [min, max]")
            elif not (_有限数(范围[0]) and _有限数(范围[1])):
                错误.append(f"坐标.{键} 必须是有限数字")
            elif float(范围[0]) >= float(范围[1]):
                错误.append(f"坐标.{键} 必须满足 min < max")
        if "等比例" in 坐标 and not isinstance(坐标["等比例"], bool):
            错误.append("坐标.等比例 必须是布尔值")
        网格 = 坐标.get("网格")
        if 网格 is not None and not isinstance(网格, dict):
            错误.append("坐标.网格 必须是对象")

    图元 = vm.get("图元")
    if not isinstance(图元, list):
        错误.append("图元 必须是数组")
    else:
        for i, 元 in enumerate(图元):
            if not isinstance(元, dict):
                错误.append(f"图元[{i}] 必须是对象")
                continue
            _校验图元(元, i, 错误)

    面板 = vm.get("面板", [])
    if not isinstance(面板, list):
        错误.append("面板 必须是数组")
    else:
        for i, 块 in enumerate(面板):
            if not isinstance(块, dict) or not isinstance(块.get("标题"), str):
                错误.append(f"面板[{i}] 必须有字符串标题")
            elif not isinstance(块.get("行", []), list):
                错误.append(f"面板[{i}].行 必须是数组")

    _校验过程(vm, 错误)
    _扫描数值(vm, "视图模型", 错误)
    return 错误


三维图元类型 = {"三角面片", "三维曲线", "三维箭头", "三维散点", "三维文字"}

三维图元字段说明: dict[str, str] = {
    "三角面片": "顶点:[[x,y,z],...] 索引:[[i,j,k],...] 样式{色,描边}",
    "三维曲线": "数据:[[x,y,z],...] 样式{色,宽,虚线} 出现{起,止}",
    "三维箭头": "起点:[x,y,z] 终点:[x,y,z] 样式{色,宽,头}",
    "三维散点": "点:[{位置:[x,y,z],标签,色,半径}] 样式{色}",
    "三维文字": "位置:[x,y,z] 内容:str 样式{色,大小,对齐,粗}",
}


def _三维点(p: Any, 名称: str, 错误: list[str]) -> bool:
    if not (isinstance(p, (list, tuple)) and len(p) == 3 and all(_有限数(v) for v in p)):
        错误.append(f"{名称} 必须是 [x, y, z] 三个有限数字")
        return False
    return True


def 校验三维视图模型(vm: dict) -> list[str]:
    """三维视图模型校验：顶点有限、索引不越界、图元类型已知。"""
    错误: list[str] = []
    if not isinstance(vm, dict):
        return ["三维视图模型必须是对象"]
    if vm.get("type") != "view_model_3d":
        错误.append('type 必须是 "view_model_3d"')
    if not isinstance(vm.get("title"), str):
        错误.append("title 必须是字符串")
    画布 = vm.get("canvas")
    if not isinstance(画布, dict):
        错误.append("canvas 必须是对象")
    else:
        for 键 in ("宽", "高"):
            if not _有限数(画布.get(键)) or float(画布[键]) <= 0:
                错误.append(f"canvas.{键} 必须是正数")
    相机 = vm.get("相机", {})
    if not isinstance(相机, dict):
        错误.append("相机 必须是对象")
    图元 = vm.get("图元")
    if not isinstance(图元, list):
        错误.append("图元 必须是数组")
    else:
        for i, 元 in enumerate(图元):
            if not isinstance(元, dict):
                错误.append(f"图元[{i}] 必须是对象")
                continue
            _校验出现(元, f"图元[{i}]", 错误)
            类型 = 元.get("类型")
            if 类型 not in 三维图元类型:
                错误.append(f"图元[{i}].类型 未知：{类型!r}")
                continue
            if 类型 == "三角面片":
                顶点 = 元.get("顶点")
                索引 = 元.get("索引")
                if not isinstance(顶点, list) or len(顶点) < 3:
                    错误.append(f"图元[{i}].顶点 至少需要 3 个点")
                else:
                    for k, p in enumerate(顶点):
                        _三维点(p, f"图元[{i}].顶点[{k}]", 错误)
                if not isinstance(索引, list) or not 索引:
                    错误.append(f"图元[{i}].索引 必须是非空数组")
                elif isinstance(顶点, list):
                    for k, tri in enumerate(索引):
                        if not (isinstance(tri, (list, tuple)) and len(tri) == 3
                                and all(isinstance(v, int) and 0 <= v < len(顶点) for v in tri)):
                            错误.append(f"图元[{i}].索引[{k}] 越界或不是三元组")
            elif 类型 == "三维曲线":
                数据 = 元.get("数据")
                if not isinstance(数据, list) or len(数据) < 2:
                    错误.append(f"图元[{i}].数据 至少需要 2 个点")
                else:
                    for k, p in enumerate(数据):
                        _三维点(p, f"图元[{i}].数据[{k}]", 错误)
            elif 类型 == "三维箭头":
                _三维点(元.get("起点"), f"图元[{i}].起点", 错误)
                _三维点(元.get("终点"), f"图元[{i}].终点", 错误)
            elif 类型 == "三维散点":
                点 = 元.get("点")
                if not isinstance(点, list) or not 点:
                    错误.append(f"图元[{i}].点 必须是非空数组")
                else:
                    for k, p in enumerate(点):
                        if not isinstance(p, dict):
                            错误.append(f"图元[{i}].点[{k}] 必须是对象")
                            continue
                        _三维点(p.get("位置"), f"图元[{i}].点[{k}].位置", 错误)
            elif 类型 == "三维文字":
                _三维点(元.get("位置"), f"图元[{i}].位置", 错误)
                if not isinstance(元.get("内容"), str):
                    错误.append(f"图元[{i}].内容 必须是字符串")
    面板 = vm.get("面板", [])
    if not isinstance(面板, list):
        错误.append("面板 必须是数组")
    _校验过程(vm, 错误)
    _扫描数值(vm, "三维视图模型", 错误)
    return 错误


def 空视图模型(标题: str, 宽: int = 900, 高: int = 560) -> dict:
    """返回带默认坐标与空图元列表的骨架。"""
    return {
        "type": "view_model",
        "title": 标题,
        "canvas": {"宽": 宽, "高": 高},
        "坐标": {
            "x": [-3.0, 3.0],
            "y": [-2.0, 2.0],
            "等比例": True,
            "网格": {"主": True, "次": False},
        },
        "图元": [],
        "面板": [],
        "过程": None,
    }
