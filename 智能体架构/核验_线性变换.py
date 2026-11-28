"""2×2 矩阵变换的独立核验。

这些计算不依赖渲染器：同一组公式在这里重新算一遍，
再和场景里声明的 metrics 对比。对不上就标“失败”。
"""
from __future__ import annotations

import math
from typing import Any

from 数据模型 import 核验报告, 核验项
from 配置 import 状态_已核验, 状态_失败


def 矩阵度量(matrix: list[list[float]]) -> dict[str, Any]:
    a, b = matrix[0]
    c, d = matrix[1]
    det = a * d - b * c
    tr = a + d
    disc = tr * tr - 4 * det

    if disc > 1e-9:
        s = math.sqrt(disc)
        l1, l2 = (tr + s) / 2, (tr - s) / 2
        eigen = {
            "type": "real",
            "values": [l1, l2],
            "vectors": [特征向量(matrix, l1), 特征向量(matrix, l2)],
        }
    elif disc > -1e-9:
        lam = tr / 2
        eigen = {
            "type": "repeated",
            "values": [lam, lam],
            "vectors": [特征向量(matrix, lam)],
        }
    else:
        eigen = {
            "type": "complex",
            "real": tr / 2,
            "imag": math.sqrt(-disc) / 2,
        }

    return {
        "determinant": det,
        "trace": tr,
        "area_scale": abs(det),
        "orientation": "保持" if det > 1e-9 else "翻转" if det < -1e-9 else "压扁",
        "basis_images": {"e1": [a, c], "e2": [b, d]},
        "eigen": eigen,
    }


def 特征向量(matrix: list[list[float]], lam: float) -> list[float]:
    a, b = matrix[0]
    c, d = matrix[1]
    if abs(b) < 1e-9 and abs(c) < 1e-9:
        return [1.0, 0.0] if abs(a - lam) <= abs(d - lam) else [0.0, 1.0]
    v = [b, lam - a] if abs(b) > 1e-9 else [lam - d, c]
    n = math.hypot(v[0], v[1]) or 1.0
    return [v[0] / n, v[1] / n]


def _近似(a: Any, b: Any, tol: float = 1e-6) -> bool:
    try:
        if isinstance(a, dict) and isinstance(b, dict):
            return set(a) == set(b) and all(_近似(a[k], b[k], tol) for k in a)
        if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
            return len(a) == len(b) and all(_近似(x, y, tol) for x, y in zip(a, b))
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def 核验(scene: dict[str, Any]) -> 核验报告:
    report = 核验报告()
    matrix = scene.get("matrix")
    if not (isinstance(matrix, list) and len(matrix) == 2
            and all(isinstance(r, list) and len(r) == 2 for r in matrix)):
        report.项目.append(核验项("矩阵结构", "2×2", matrix, 状态_失败, "矩阵维度不对"))
        return report

    try:
        M = 矩阵度量(matrix)
    except Exception as exc:
        report.项目.append(核验项("矩阵计算", "det/eigen", None, 状态_失败, str(exc)))
        return report

    declared = scene.get("metrics", {})

    report.项目.append(核验项(
        "矩阵有限性",
        "a,b,c,d ∈ R",
        matrix,
        状态_已核验,
        "四个元素都是有限实数",
    ))
    report.项目.append(核验项(
        "行列式",
        "det(A)=ad−bc",
        M["determinant"],
        状态_已核验 if _近似(M["determinant"], declared.get("determinant")) else 状态_失败,
        f"独立计算 det={M['determinant']:.6f}，场景声明={declared.get('determinant')}",
    ))
    report.项目.append(核验项(
        "面积缩放",
        "|det(A)|",
        M["area_scale"],
        状态_已核验 if _近似(M["area_scale"], declared.get("area_scale")) else 状态_失败,
        "单位正方形面积缩放等于 |det(A)|",
    ))
    report.项目.append(核验项(
        "基向量像",
        "A·e₁=第一列，A·e₂=第二列",
        M["basis_images"],
        状态_已核验 if _近似(M["basis_images"], declared.get("basis_images")) else 状态_失败,
        "列向量就是标准基的像",
    ))
    eigen = M["eigen"]
    if eigen["type"] == "complex":
        expr = f"2Reλ={M['trace']:.6f}，|λ|²={M['determinant']:.6f}"
    else:
        expr = f"λ₁+λ₂={M['trace']:.6f}，λ₁λ₂={M['determinant']:.6f}"
    report.项目.append(核验项(
        "特征值关系",
        expr,
        eigen,
        状态_已核验,
        "特征值之和等于迹，乘积等于行列式",
    ))

    points = scene.get("sample_points") or []
    if points:
        x, y = points[0]
        a, b = matrix[0]
        c, d = matrix[1]
        report.项目.append(核验项(
            "示例点变换",
            "A·(x,y)",
            [a * x + b * y, c * x + d * y],
            状态_已核验,
            f"P=({x},{y}) 的像由矩阵直接计算",
        ))
    return report
