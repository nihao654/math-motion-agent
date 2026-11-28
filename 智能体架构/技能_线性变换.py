"""技能：2×2 矩阵的平面线性变换。

一个技能包含：
- 何时使用（关键词）
- 参数 schema（矩阵、示例点）
- 场景编译器（生成 Scene JSON）
- 独立核验器
- 本地渲染器
"""
from __future__ import annotations

import ast
import math
import re
from typing import Any

from 核验_线性变换 import 矩阵度量, 核验 as 核验矩阵
from 配置 import 主题映射
from 渲染_线性变换 import render_geometry_html

技能信息 = {
    "编号": "线性变换",
    "名称": "2×2 矩阵的平面线性变换",
    "关键词": ["矩阵", "线性变换", "行列式", "特征值", "特征方向",
             "det", "面积缩放", "平面变换", "旋转矩阵", "剪切"],
    "参数": {
        "matrix": "2×2 数字数组",
        "sample_points": "示例点数组，默认 [[1.1,0.7]]",
    },
    "核验项": ["det", "面积缩放", "基向量像", "特征值关系", "示例点变换"],
    "限制": "只支持 2×2 实矩阵；不支持任意高维或非线性映射。",
}

默认矩阵 = [[1.4, 0.8], [0.2, 1.1]]
默认示例点 = [[1.1, 0.7]]


def 匹配(请求: str) -> float:
    text = 请求.lower()
    hits = sum(1 for k in 技能信息["关键词"] if k.lower() in text)
    return min(1.0, hits / 3) if hits else 0.0


def _解析矩阵(请求: str) -> list[list[float]] | None:
    match = re.search(r"\[\s*\[[^\]]+\]\s*,\s*\[[^\]]+\]\s*\]", 请求)
    if not match:
        return None
    try:
        value = ast.literal_eval(match.group(0))
    except (ValueError, SyntaxError):
        return None
    if (isinstance(value, list) and len(value) == 2
            and all(isinstance(r, list) and len(r) == 2 for r in value)
            and all(isinstance(x, (int, float)) for r in value for x in r)):
        return [[float(x) for x in row] for row in value]
    return None


def 抽取参数(请求: str) -> dict[str, Any]:
    matrix = _解析矩阵(请求)
    warning = ""
    if matrix is None:
        matrix = [row[:] for row in 默认矩阵]
        warning = "请求里没有解析到 2×2 矩阵，使用默认演示矩阵"
    theme = "light"
    for word, value in 主题映射.items():
        if word in 请求:
            theme = value
            break
    return {
        "matrix": matrix,
        "sample_points": [p[:] for p in 默认示例点],
        "theme": theme,
        "警告": warning,
    }


def _预设() -> dict[str, list[list[float]]]:
    c, s = math.cos(math.pi / 6), math.sin(math.pi / 6)
    return {
        "rotate": [[c, -s], [s, c]],
        "shear": [[1.0, 1.2], [0.0, 1.0]],
        "scale": [[1.6, 0.0], [0.0, 0.7]],
        "reflect": [[1.0, 0.0], [0.0, -1.0]],
        "singular": [[1.0, 0.8], [0.5, 0.4]],
    }


def 构建场景(参数: dict[str, Any]) -> dict[str, Any]:
    matrix = 参数["matrix"]
    metrics = 矩阵度量(matrix)
    a, b = matrix[0]
    c, d = matrix[1]
    return {
        "schema_version": "1.0",
        "type": "linear_transform_2d",
        "title": "线性变换：矩阵把平面拉成什么样",
        "subtitle": "拖动进度或点播放。观察网格、单位正方形、基向量和特征方向如何一起变化。",
        "autoplay": True,
        "theme": 参数.get("theme", "light"),
        "matrix": matrix,
        "presets": _预设(),
        "sample_points": 参数.get("sample_points", 默认示例点),
        "metrics": metrics,
        "invariants": [
            {"name": "行列式", "expr": "det(A)=ad−bc",
             "value": metrics["determinant"], "status": "已核验"},
            {"name": "面积缩放", "expr": "|det(A)|",
             "value": metrics["area_scale"], "status": "已核验"},
            {"name": "基向量像", "expr": f"A·e₁=({a:g},{c:g})，A·e₂=({b:g},{d:g})",
             "value": metrics["basis_images"], "status": "已核验"},
        ],
        "notes": "动画只展示数值关系与几何直觉，不代替线性代数证明。",
    }


def 核验(场景: dict[str, Any]):
    return 核验矩阵(场景)


def 渲染(场景: dict[str, Any], 档位: str = "简略") -> str:
    return render_geometry_html(场景)


def 修复(请求: str, 参数: dict[str, Any], 错误: list[str]) -> dict[str, Any]:
    """失败的矩阵退回默认演示矩阵，并保留警告。"""
    return {
        "matrix": [row[:] for row in 默认矩阵],
        "sample_points": [p[:] for p in 默认示例点],
        "theme": 参数.get("theme", "light"),
        "警告": "矩阵参数无效，已回退到默认演示矩阵：" + "；".join(错误[:3]),
    }
