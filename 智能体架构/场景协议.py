"""场景协议：所有技能都把结果编译成同一种 Scene JSON。

这一层是“防错第一道闸门”：
- 模型不能直接写 HTML/绘图代码，只能填受控字段；
- 字段类型、范围、维度不对，就在渲染前被拒绝；
- 不通过协议检查的场景不会进入正式输出。
"""
from __future__ import annotations

import math
from typing import Any

支持主题 = {"dark", "light"}


def _是数(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _校验主题(scene: dict[str, Any], 错误: list[str]) -> None:
    theme = scene.get("theme")
    if theme is not None and theme not in 支持主题:
        错误.append(f"theme 只能是 {支持主题}，当前是 {theme!r}")


def _校验线性变换(scene: dict[str, Any], 错误: list[str]) -> None:
    matrix = scene.get("matrix")
    if not (isinstance(matrix, list) and len(matrix) == 2
            and all(isinstance(row, list) and len(row) == 2 for row in matrix)):
        错误.append("matrix 必须是 2×2 数组")
        return
    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            if not _是数(value):
                错误.append(f"matrix[{i}][{j}] 不是有限数字：{value!r}")

    a, b = matrix[0]
    c, d = matrix[1]
    det = a * d - b * c
    if not math.isfinite(det):
        错误.append("行列式不是有限数")

    points = scene.get("sample_points", [])
    if not isinstance(points, list) or not points:
        错误.append("sample_points 必须是非空数组")
    else:
        for point in points:
            if not (isinstance(point, list) and len(point) == 2 and all(_是数(x) for x in point)):
                错误.append(f"sample_point 非法：{point!r}")

    metrics = scene.get("metrics")
    if not isinstance(metrics, dict):
        错误.append("缺少 metrics 对象")
    elif not _是数(metrics.get("determinant")):
        错误.append("metrics.determinant 缺失或不是数字")


def _校验拓扑曲面(scene: dict[str, Any], 错误: list[str]) -> None:
    surfaces = scene.get("surfaces")
    if not isinstance(surfaces, dict) or not surfaces:
        错误.append("surfaces 必须是非空对象")
        return
    allowed = {"mobius", "klein", "torus", "sphere"}
    for key, surface in surfaces.items():
        if not isinstance(surface, dict):
            错误.append(f"曲面 {key} 不是对象")
            continue
        kind = surface.get("kind")
        if kind not in allowed:
            错误.append(f"曲面 {key} 的 kind 非法：{kind!r}")
        for field_name in ("R", "r", "w", "radius"):
            if field_name in surface and not _是数(surface[field_name]):
                错误.append(f"曲面 {key}.{field_name} 不是有限数字")
        if kind == "mobius":
            if not (_是数(surface.get("R")) and _是数(surface.get("w"))):
                错误.append("Möbius 带必须有 R 和 w")
        if kind == "torus":
            if not (_是数(surface.get("R")) and _是数(surface.get("r"))):
                错误.append("环面必须有 R 和 r")
        if kind == "sphere":
            if not _是数(surface.get("radius")):
                错误.append("球面必须有 radius")
        if kind == "klein":
            if not (_是数(surface.get("R")) and float(surface["R"]) > 0):
                错误.append("Klein 瓶必须有正的 R")
        if not isinstance(surface.get("facts"), dict):
            错误.append(f"曲面 {key} 缺少 facts")

    default = scene.get("default")
    if default not in surfaces:
        错误.append(f"default={default!r} 不在 surfaces 中")


def _校验微分几何(scene: dict[str, Any], 错误: list[str]) -> None:
    family = scene.get("family")
    if not isinstance(family, dict):
        错误.append("缺少 family")
        return
    for key in ("uMin", "uMax", "vMin", "vMax"):
        if not _是数(family.get(key)):
            错误.append(f"family.{key} 不是有限数字")
    if _是数(family.get("uMin")) and _是数(family.get("uMax")) and family["uMin"] >= family["uMax"]:
        错误.append("family.uMin 必须小于 uMax")
    if _是数(family.get("vMin")) and _是数(family.get("vMax")) and family["vMin"] >= family["vMax"]:
        错误.append("family.vMin 必须小于 vMax")
    for key in ("uSegments", "vSegments"):
        value = family.get(key)
        if not (isinstance(value, int) and value >= 8):
            错误.append(f"family.{key} 必须是 ≥8 的整数")

    sample = scene.get("samplePoint")
    if not (isinstance(sample, dict) and _是数(sample.get("u")) and _是数(sample.get("v"))):
        错误.append("samplePoint 必须包含有限的 u、v")

    steps = scene.get("steps")
    if not isinstance(steps, list) or len(steps) < 3:
        错误.append("steps 至少需要 3 步")
    else:
        for i, step in enumerate(steps):
            if not isinstance(step, dict):
                错误.append(f"steps[{i}] 不是对象")
                continue
            if not str(step.get("title", "")).strip():
                错误.append(f"steps[{i}] 缺少 title")
            if not str(step.get("body", "")).strip():
                错误.append(f"steps[{i}] 缺少 body")
            t = step.get("t")
            if not (_是数(t) and 0 <= float(t) <= 1):
                错误.append(f"steps[{i}].t 必须在 [0,1]")

    if not _是数(scene.get("curveV")):
        错误.append("缺少 curveV")




def _校验集合(scene: dict[str, Any], 错误: list[str]) -> None:
    sets = scene.get("sets")
    if not isinstance(sets, list) or not sets:
        错误.append("sets 必须是非空数组")
        return
    for i, s in enumerate(sets):
        if not isinstance(s, dict):
            错误.append(f"sets[{i}] 不是对象")
            continue
        if not str(s.get("name", "")).strip():
            错误.append(f"sets[{i}] 缺少 name")
        if not isinstance(s.get("elements"), list):
            错误.append(f"sets[{i}] 缺少 elements 数组")
    if not str(scene.get("expression", "")).strip():
        错误.append("expression 不能为空")
    diagram = scene.get("diagram")
    if diagram not in {"venn", "elements", "product", "relation", "lattice", "numberline"}:
        错误.append(f"diagram 非法：{diagram!r}")
    result_type = scene.get("result_type")
    if result_type not in {"set", "power", "product", "truth", "relation"}:
        错误.append(f"result_type 非法：{result_type!r}")
    if diagram == "venn" and len(sets) > 3:
        错误.append("维恩图最多支持 3 个集合")
    if diagram == "product" and len(sets) < 2:
        错误.append("笛卡尔积至少需要 2 个集合")
    if diagram == "relation" and not isinstance(scene.get("relation"), list):
        错误.append("关系图缺少 relation 数组")
    if diagram == "lattice" and not str(scene.get("base_set", "")).strip():
        错误.append("幂集格缺少 base_set")



def _校验黎曼几何(scene: dict[str, Any], 错误: list[str]) -> None:
    lat = scene.get("latitude_deg")
    if not (_是数(lat) and 5 <= float(lat) <= 90):
        错误.append("latitude_deg 必须在 [5,90]")
    radius = scene.get("radius", 1.0)
    if not (_是数(radius) and float(radius) > 0):
        错误.append("radius 必须为正")
    expected = scene.get("expected")
    if not isinstance(expected, dict) or not _是数(expected.get("holonomy_rad")):
        错误.append("expected.holonomy_rad 缺失")


def _校验最优化FONC(scene: dict[str, Any], 错误: list[str]) -> None:
    region = scene.get("region")
    if not isinstance(region, dict):
        错误.append("缺少 region")
    else:
        for key in ("a", "b"):
            if not (_是数(region.get(key)) and float(region[key]) > 0):
                错误.append(f"region.{key} 必须为正数")

    objective = scene.get("objective")
    if not isinstance(objective, dict):
        错误.append("缺少 objective")
    else:
        for key in ("alpha", "beta"):
            if not _是数(objective.get(key)):
                错误.append(f"objective.{key} 不是有限数字")

    contours = scene.get("contours")
    if not (isinstance(contours, list) and contours and all(_是数(c) for c in contours)):
        错误.append("contours 必须是非空有限数字数组")

    points = scene.get("points")
    if not (isinstance(points, list) and len(points) == 2):
        错误.append("points 必须恰好包含 x1、x2 两个点")
    else:
        for i, p in enumerate(points):
            if not isinstance(p, dict):
                错误.append(f"points[{i}] 不是对象")
                continue
            if p.get("name") not in {"x1", "x2"}:
                错误.append(f"points[{i}].name 必须是 x1 或 x2")
            for key in ("theta_deg", "psi_deg"):
                if not _是数(p.get(key)):
                    错误.append(f"points[{i}].{key} 不是有限数字")
            pos = p.get("position")
            if not (isinstance(pos, list) and len(pos) == 2 and all(_是数(v) for v in pos)):
                错误.append(f"points[{i}].position 必须是二维坐标")
            grad = p.get("gradient")
            if not (isinstance(grad, list) and len(grad) == 2 and all(_是数(v) for v in grad)):
                错误.append(f"points[{i}].gradient 必须是二维向量")
            for key in ("dot_d", "angle_deg", "min_dot", "g_tangent"):
                if not _是数(p.get(key)):
                    错误.append(f"points[{i}].{key} 不是有限数字")
            if not isinstance(p.get("fonc"), bool):
                错误.append(f"points[{i}].fonc 必须是布尔值")

    expected = scene.get("expected")
    if not isinstance(expected, dict):
        错误.append("缺少 expected")
    else:
        for name in ("x1", "x2"):
            item = expected.get(name)
            if not isinstance(item, dict) or not isinstance(item.get("fonc"), bool):
                错误.append(f"expected.{name}.fonc 缺失或不是布尔值")
            elif not _是数(item.get("min_dot")):
                错误.append(f"expected.{name}.min_dot 缺失")

    steps = scene.get("steps")
    if not (isinstance(steps, list) and len(steps) >= 4):
        错误.append("steps 至少需要 4 步")
    else:
        for i, step in enumerate(steps):
            if not isinstance(step, dict):
                错误.append(f"steps[{i}] 不是对象")
                continue
            if not str(step.get("title", "")).strip():
                错误.append(f"steps[{i}] 缺少 title")
            if not str(step.get("body", "")).strip():
                错误.append(f"steps[{i}] 缺少 body")


def _校验水平集(scene: dict[str, Any], 错误: list[str]) -> None:
    fn = scene.get("function")
    if not isinstance(fn, dict):
        错误.append("缺少 function")
    else:
        if not str(fn.get("formula", "")).strip():
            错误.append("function.formula 不能为空")
        if fn.get("kind") != "double_well":
            错误.append(f"function.kind 非法：{fn.get('kind')!r}")
        domain = fn.get("domain")
        if not isinstance(domain, dict):
            错误.append("缺少 function.domain")
        else:
            for key in ("xmin", "xmax", "ymin", "ymax"):
                if not _是数(domain.get(key)):
                    错误.append(f"function.domain.{key} 不是有限数字")
            if (_是数(domain.get("xmin")) and _是数(domain.get("xmax"))
                    and float(domain["xmin"]) >= float(domain["xmax"])):
                错误.append("domain.xmin 必须小于 xmax")
            if (_是数(domain.get("ymin")) and _是数(domain.get("ymax"))
                    and float(domain["ymin"]) >= float(domain["ymax"])):
                错误.append("domain.ymin 必须小于 ymax")
        if not (_是数(fn.get("a")) and float(fn["a"]) > 0):
            错误.append("function.a 必须为正")
        wells = fn.get("wells")
        if not (isinstance(wells, list) and len(wells) == 2
                and all(isinstance(w, list) and len(w) == 3 and all(_是数(v) for v in w)
                        for w in wells)):
            错误.append("function.wells 必须是 2 个三维点")
        saddle = fn.get("saddle")
        if not (isinstance(saddle, list) and len(saddle) == 3
                and all(_是数(v) for v in saddle)):
            错误.append("function.saddle 必须是三维点")

    level = scene.get("level")
    if not (_是数(level) and 0.05 <= float(level) <= 0.95):
        错误.append("level 必须在 [0.05,0.95]")

    refs = scene.get("reference_levels")
    if not (isinstance(refs, list) and refs and all(_是数(c) for c in refs)):
        错误.append("reference_levels 必须是非空有限数字数组")

    expected = scene.get("expected")
    if not isinstance(expected, dict):
        错误.append("缺少 expected")
    else:
        comps = expected.get("components")
        if not (isinstance(comps, int) and comps >= 1):
            错误.append("expected.components 必须是正整数")
        for key in ("max_level_error", "max_orthogonality_error",
                    "max_polyline_deviation_deg", "saddle_value"):
            if not _是数(expected.get(key)):
                错误.append(f"expected.{key} 不是有限数字")
        if not isinstance(expected.get("sublevel_components"), int):
            错误.append("expected.sublevel_components 必须是整数")

    steps = scene.get("steps")
    if not (isinstance(steps, list) and len(steps) >= 4):
        错误.append("steps 至少需要 4 步")
    else:
        for i, step in enumerate(steps):
            if not isinstance(step, dict):
                错误.append(f"steps[{i}] 不是对象")
                continue
            if not str(step.get("title", "")).strip():
                错误.append(f"steps[{i}] 缺少 title")
            if not str(step.get("body", "")).strip():
                错误.append(f"steps[{i}] 缺少 body")


def _校验最速下降(scene: dict[str, Any], 错误: list[str]) -> None:
    problem = scene.get("problem")
    if not isinstance(problem, dict):
        错误.append("缺少 problem")
    else:
        for key in ("lambda1", "lambda2"):
            if not (_是数(problem.get(key)) and float(problem[key]) > 0):
                错误.append(f"problem.{key} 必须为正")
        if not _是数(problem.get("condition_number")):
            错误.append("problem.condition_number 不是有限数字")
        matrix = problem.get("matrix")
        if not (isinstance(matrix, list) and len(matrix) == 2
                and all(isinstance(row, list) and len(row) == 2 for row in matrix)):
            错误.append("problem.matrix 必须是 2×2 数组")

    start = scene.get("start")
    if not (isinstance(start, list) and len(start) == 2 and all(_是数(v) for v in start)):
        错误.append("start 必须是二维点")

    steps = scene.get("steps")
    if not (isinstance(steps, int) and 1 <= steps <= 12):
        错误.append("steps 必须是 1–12 的整数")

    iters = scene.get("iterates")
    if not (isinstance(iters, list) and isinstance(steps, int) and len(iters) == steps + 1):
        错误.append("iterates 必须包含 steps+1 个点")
    else:
        for i, it in enumerate(iters):
            if not isinstance(it, dict):
                错误.append(f"iterates[{i}] 不是对象")
                continue
            for key in ("x", "y", "f"):
                if not _是数(it.get(key)):
                    错误.append(f"iterates[{i}].{key} 不是有限数字")
            if i < steps and not _是数(it.get("alpha")):
                错误.append(f"iterates[{i}].alpha 不是有限数字")

    expected = scene.get("expected")
    if not isinstance(expected, dict):
        错误.append("缺少 expected")
    else:
        for key in ("max_orthogonality", "min_decrease", "max_recurrence_error",
                    "max_level_error", "max_tangency_error", "max_line_search_error",
                    "final_norm", "condition_number"):
            if not _是数(expected.get(key)):
                错误.append(f"expected.{key} 不是有限数字")

    texts = scene.get("steps_text")
    if not (isinstance(texts, list) and len(texts) >= 4):
        错误.append("steps_text 至少需要 4 步")
    else:
        for i, st in enumerate(texts):
            if not isinstance(st, dict):
                错误.append(f"steps_text[{i}] 不是对象")
                continue
            if not str(st.get("title", "")).strip():
                错误.append(f"steps_text[{i}] 缺少 title")
            if not str(st.get("body", "")).strip():
                错误.append(f"steps_text[{i}] 缺少 body")


def _校验牛顿法(scene: dict[str, Any], 错误: list[str]) -> None:
    problem = scene.get("problem")
    if not isinstance(problem, dict):
        错误.append("缺少 problem")
    else:
        for key in ("lambda1", "lambda2"):
            if not (_是数(problem.get(key)) and float(problem[key]) > 0):
                错误.append(f"problem.{key} 必须为正")
        matrix = problem.get("matrix")
        if not (isinstance(matrix, list) and len(matrix) == 2
                and all(isinstance(row, list) and len(row) == 2 for row in matrix)):
            错误.append("problem.matrix 必须是 2×2 数组")

    start = scene.get("start")
    if not (isinstance(start, list) and len(start) == 2 and all(_是数(v) for v in start)):
        错误.append("start 必须是二维点")

    steps = scene.get("sd_steps")
    if not (isinstance(steps, int) and 1 <= steps <= 12):
        错误.append("sd_steps 必须是 1–12 的整数")

    newton = scene.get("newton")
    if not isinstance(newton, dict):
        错误.append("缺少 newton")
    else:
        for key in ("x", "y", "error", "residual"):
            if not _是数(newton.get(key)):
                错误.append(f"newton.{key} 不是有限数字")
        direction = newton.get("direction")
        if not (isinstance(direction, list) and len(direction) == 2
                and all(_是数(v) for v in direction)):
            错误.append("newton.direction 必须是二维向量")

    sd = scene.get("sd")
    if not isinstance(sd, dict):
        错误.append("缺少 sd")
    else:
        points = sd.get("points")
        if not (isinstance(points, list) and isinstance(steps, int)
                and len(points) == steps + 1):
            错误.append("sd.points 必须包含 sd_steps+1 个点")
        else:
            for i, p in enumerate(points):
                if not isinstance(p, dict) or not all(_是数(p.get(k)) for k in ("x", "y", "f")):
                    错误.append(f"sd.points[{i}] 非法")
        for key in ("final_error", "angle_to_newton", "max_orthogonality", "min_decrease"):
            if not _是数(sd.get(key)):
                错误.append(f"sd.{key} 不是有限数字")

    expected = scene.get("expected")
    if not isinstance(expected, dict):
        错误.append("缺少 expected")
    else:
        for key in ("newton_error", "newton_residual", "angle", "sd_final_error",
                    "sd_max_orthogonality"):
            if not _是数(expected.get(key)):
                错误.append(f"expected.{key} 不是有限数字")
        if not isinstance(expected.get("eigen_start"), bool):
            错误.append("expected.eigen_start 必须是布尔值")

    texts = scene.get("steps_text")
    if not (isinstance(texts, list) and len(texts) >= 4):
        错误.append("steps_text 至少需要 4 步")
    else:
        for i, st in enumerate(texts):
            if not isinstance(st, dict) or not str(st.get("title", "")).strip() or not str(st.get("body", "")).strip():
                错误.append(f"steps_text[{i}] 缺少 title/body")


def _校验_导数切线(scene: dict[str, Any], 错误: list[str]) -> None:
    func = scene.get("function")
    if not isinstance(func, dict):
        错误.append("缺少 function")
    else:
        if not _是数(func.get("a")):
            错误.append("function.a 不是有限数字")
        if not _是数(func.get("b")):
            错误.append("function.b 不是有限数字")
    dom = scene.get("domain")
    if not isinstance(dom, dict):
        错误.append("缺少 domain")
    else:
        for k in ("xmin", "xmax", "ymin", "ymax"):
            if not _是数(dom.get(k)):
                错误.append(f"domain.{k} 不是有限数字")
        if _是数(dom.get("xmin")) and _是数(dom.get("xmax")) and dom["xmin"] >= dom["xmax"]:
            错误.append("domain.xmin 必须小于 xmax")
        if _是数(dom.get("ymin")) and _是数(dom.get("ymax")) and dom["ymin"] >= dom["ymax"]:
            错误.append("domain.ymin 必须小于 ymax")
    for k in ("x0", "hMax", "hMin"):
        if not _是数(scene.get(k)):
            错误.append(f"{k} 不是有限数字")
    if _是数(scene.get("hMax")) and scene["hMax"] <= 0:
        错误.append("hMax 必须为正")
    if _是数(scene.get("hMin")) and scene["hMin"] <= 0:
        错误.append("hMin 必须为正")


def _校验_特征向量(scene: dict[str, Any], 错误: list[str]) -> None:
    m = scene.get("matrix")
    if not (isinstance(m, list) and len(m) == 2 and all(isinstance(row, list) and len(row) == 2 for row in m)):
        错误.append("matrix 必须是 2×2 数组")
    elif not all(_是数(x) for row in m for x in row):
        错误.append("matrix 元素必须是有限数字")
    seg = scene.get("circleSegments", 160)
    if not isinstance(seg, int) or isinstance(seg, bool) or seg < 8:
        错误.append("circleSegments 必须是 >=8 的整数")


def _校验_向量场(scene: dict[str, Any], 错误: list[str]) -> None:
    system = scene.get("system")
    if not isinstance(system, dict):
        错误.append("缺少 system")
    else:
        m = system.get("matrix")
        if not (isinstance(m, list) and len(m) == 2 and all(isinstance(row, list) and len(row) == 2 for row in m)):
            错误.append("system.matrix 必须是 2×2 数组")
        elif not all(_是数(x) for row in m for x in row):
            错误.append("system.matrix 元素必须是有限数字")
    dom = scene.get("domain")
    if not isinstance(dom, dict):
        错误.append("缺少 domain")
    else:
        for k in ("xmin", "xmax", "ymin", "ymax"):
            if not _是数(dom.get(k)):
                错误.append(f"domain.{k} 不是有限数字")
        if _是数(dom.get("xmin")) and _是数(dom.get("xmax")) and dom["xmin"] >= dom["xmax"]:
            错误.append("domain.xmin 必须小于 xmax")
    grid = scene.get("grid", 13)
    if not isinstance(grid, int) or isinstance(grid, bool) or grid < 3:
        错误.append("grid 必须是 >=3 的整数")
    pts = scene.get("initialPoints")
    if not isinstance(pts, list) or not pts:
        错误.append("initialPoints 必须是非空数组")
    for k in ("duration", "step"):
        if not _是数(scene.get(k)) or scene[k] <= 0:
            错误.append(f"{k} 必须是正数")


def _校验_保角映射(scene: dict[str, Any], 错误: list[str]) -> None:
    mapping = scene.get("map")
    if not isinstance(mapping, dict):
        错误.append("缺少 map")
    elif not _是数(mapping.get("power")) or mapping["power"] <= 0:
        错误.append("map.power 必须是正数")
    dom = scene.get("domain")
    if not isinstance(dom, dict):
        错误.append("缺少 domain")
    else:
        if not _是数(dom.get("radius")) or dom["radius"] <= 0:
            错误.append("domain.radius 必须是正数")
        for k in ("thetaMin", "thetaMax"):
            if not _是数(dom.get(k)):
                错误.append(f"domain.{k} 不是有限数字")
    grid = scene.get("grid", 9)
    if not isinstance(grid, int) or isinstance(grid, bool) or grid < 3:
        错误.append("grid 必须是 >=3 的整数")


def _校验_中心极限(scene: dict[str, Any], 错误: list[str]) -> None:
    dist = scene.get("distribution")
    if not isinstance(dist, dict):
        错误.append("缺少 distribution")
    else:
        for k in ("a", "b"):
            if not _是数(dist.get(k)):
                错误.append(f"distribution.{k} 不是有限数字")
    frames = scene.get("nFrames")
    if not (isinstance(frames, list) and frames):
        错误.append("nFrames 必须是非空数组")
    elif not all(isinstance(n, int) and not isinstance(n, bool) and n > 0 for n in frames):
        错误.append("nFrames 必须是正整数")
    for k in ("samples", "bins", "seed"):
        if not isinstance(scene.get(k), int) or isinstance(scene.get(k), bool):
            错误.append(f"{k} 必须是整数")
    if isinstance(scene.get("samples"), int) and scene["samples"] <= 0:
        错误.append("samples 必须为正")
    if isinstance(scene.get("bins"), int) and scene["bins"] < 2:
        错误.append("bins 必须 >=2")


def _校验_群作用对照(scene: dict[str, Any], 错误: list[str]) -> None:
    plane = scene.get("plane")
    if not isinstance(plane, dict):
        错误.append("缺少 plane")
    else:
        n = plane.get("n")
        if not isinstance(n, int) or isinstance(n, bool) or not (3 <= n <= 8):
            错误.append("plane.n 必须是 3 到 8 的整数")
        pt = plane.get("point")
        if not (isinstance(pt, list) and len(pt) == 2 and all(_是数(x) for x in pt)):
            错误.append("plane.point 必须是两个有限数字")
    solid = scene.get("solid")
    if not isinstance(solid, dict):
        错误.append("缺少 solid")
    else:
        if not _是数(solid.get("circumradius")) or solid["circumradius"] <= 0:
            错误.append("solid.circumradius 必须是正数")
    expected = scene.get("expected")
    if not isinstance(expected, dict):
        错误.append("缺少 expected")
    else:
        for key in ("planeOrder", "planeOrbit", "planeStabilizer", "solidOrder",
                    "solidVertexOrbit", "solidVertexStabilizer", "solidEdgeOrbit",
                    "solidEdgeStabilizer"):
            if not _是数(expected.get(key)):
                错误.append(f"expected.{key} 不是有限数字")


def _校验渲染档位(scene: dict[str, Any], 错误: list[str]) -> None:
    档位 = scene.get("渲染档位", "精致")
    if 档位 not in {"简略", "精致"}:
        错误.append(f'渲染档位 只能是 "简略" 或 "精致"，当前是 {档位!r}')


def 校验场景(scene: dict[str, Any]) -> list[str]:
    """返回错误列表；空列表表示协议通过。"""
    if not isinstance(scene, dict):
        return ["场景不是 JSON 对象"]
    错误: list[str] = []
    kind = scene.get("type")
    if kind == "linear_transform_2d":
        _校验线性变换(scene, 错误)
    elif kind == "topology_surface_3d":
        _校验拓扑曲面(scene, 错误)
    elif kind == "differential_geometry_isometric_family":
        _校验微分几何(scene, 错误)
    elif kind == "set_theory_visualization":
        _校验集合(scene, 错误)
    elif kind == "riemannian_holonomy":
        _校验黎曼几何(scene, 错误)
    elif kind == "optimization_fonc_geometry":
        _校验最优化FONC(scene, 错误)
    elif kind == "level_set_geometry":
        _校验水平集(scene, 错误)
    elif kind == "steepest_descent_path":
        _校验最速下降(scene, 错误)
    elif kind == "newton_quadratic":
        _校验牛顿法(scene, 错误)
    elif kind == "derivative_tangent":
        _校验_导数切线(scene, 错误)
    elif kind == "eigen_directions":
        _校验_特征向量(scene, 错误)
    elif kind == "ode_vector_field":
        _校验_向量场(scene, 错误)
    elif kind == "complex_conformal_map":
        _校验_保角映射(scene, 错误)
    elif kind == "central_limit_theorem":
        _校验_中心极限(scene, 错误)
    elif kind == "group_action_contrast":
        _校验_群作用对照(scene, 错误)
    else:
        错误.append(f"未知场景类型：{kind!r}")
    _校验主题(scene, 错误)
    _校验渲染档位(scene, 错误)
    return 错误


def 场景摘要(scene: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": scene.get("type"),
        "title": scene.get("title"),
        "theme": scene.get("theme", "light"),
    }
