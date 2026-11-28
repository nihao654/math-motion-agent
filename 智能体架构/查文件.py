"""按“图型类别”给出最小文件清单，避免 AI 全仓搜索。

用法：
    py 智能体架构\\查文件.py "请画最速下降路径，kappa=3"
    py 智能体架构\\查文件.py --类型 topology_surface_3d
    py 智能体架构\\查文件.py "A={1,2}, B={2,3}，求 A∩B" --json
"""
from __future__ import annotations

import ast
import importlib
import inspect
import json
import sys
from pathlib import Path

from 技能文件索引 import 任务类型, 分类清单, 按任务, 按场景类型, 查
from 技能注册表 import 不支持请求
import 视图模型 as 视图模型模块

架构目录 = Path(__file__).resolve().parent
项目根目录 = 架构目录.parent

场景文件 = {
    "最速下降": "展示素材/应用/最速下降场景.json",
    "牛顿法": "展示素材/应用/牛顿法场景.json",
    "水平集": "展示素材/应用/水平集场景.json",
    "最优化FONC": "展示素材/应用/场景.json",
    "集合可视化": "输出/集合_intersection_88b163.json",
    "线性变换": "输出/线性变换场景.json",
    "拓扑曲面": "输出/拓扑曲面场景.json",
    "微分几何": "输出/微分几何场景.json",
    "黎曼几何": "输出/黎曼几何场景.json",
}
三维技能 = {"拓扑曲面", "微分几何", "黎曼几何"}


def _注册行号() -> int:
    source = (架构目录 / "图型注册表.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
        else:
            continue
        if any(getattr(t, "id", None) == "图型表" for t in targets):
            return int(node.end_lineno or 0)
    return 0


def _截断(text: object, n: int = 70) -> str:
    s = str(text or "")
    return s if len(s) <= n else s[:n] + "…"


def _关键字段(scene: dict) -> dict:
    类型 = scene.get("type")
    if 类型 == "steepest_descent_path":
        p = scene.get("problem", {})
        return {"problem": {"lambda1": p.get("lambda1"), "lambda2": p.get("lambda2")},
                "start": scene.get("start"), "steps": scene.get("steps")}
    if 类型 == "newton_quadratic":
        p = scene.get("problem", {})
        return {"problem": {"lambda1": p.get("lambda1"), "lambda2": p.get("lambda2")},
                "start": scene.get("start"), "sd_steps": scene.get("sd_steps")}
    if 类型 == "level_set_geometry":
        f = scene.get("function", {})
        return {"function": {"kind": f.get("kind"), "a": f.get("a"), "domain": f.get("domain")},
                "level": scene.get("level"), "reference_levels": (scene.get("reference_levels") or [])[:3]}
    if 类型 == "optimization_fonc_geometry":
        return {"region": {"a": scene.get("region", {}).get("a"), "b": scene.get("region", {}).get("b")},
                "objective": {"alpha": scene.get("objective", {}).get("alpha"),
                              "beta": scene.get("objective", {}).get("beta")},
                "contours": scene.get("contours")}
    if 类型 == "set_theory_visualization":
        sets = [{"name": s.get("name"), "elements": (s.get("elements") or [])[:6]}
                for s in (scene.get("sets") or [])]
        return {"expression": scene.get("expression"), "operation": scene.get("operation"),
                "diagram": scene.get("diagram"), "sets": sets,
                "universe": (scene.get("universe") or [])[:8], "result": scene.get("result")}
    if 类型 == "linear_transform_2d":
        m = scene.get("metrics", {})
        return {"matrix": scene.get("matrix"), "sample_points": scene.get("sample_points"),
                "metrics": {"determinant": m.get("determinant"), "trace": m.get("trace")}}
    if 类型 == "topology_surface_3d":
        return {"default": scene.get("default"), "surfaces": list((scene.get("surfaces") or {}).keys())}
    if 类型 == "differential_geometry_isometric_family":
        return {"family": scene.get("family"), "samplePoint": scene.get("samplePoint"),
                "curveV": scene.get("curveV"), "colors": scene.get("colors")}
    if 类型 == "riemannian_holonomy":
        return {"latitude_deg": scene.get("latitude_deg"), "radius": scene.get("radius"),
                "expected": scene.get("expected")}
    return {k: scene[k] for k in list(scene)[:3]}


def _最小场景(信息: dict) -> tuple[str, str]:
    相对 = 场景文件.get(信息["技能"], "")
    路径 = 项目根目录 / 相对 if 相对 else None
    if not 路径 or not 路径.exists():
        return "（未找到示例场景）", 相对
    scene = json.loads(路径.read_text(encoding="utf-8"))
    摘要 = {"type": scene.get("type"), "title": _截断(scene.get("title"), 40),
            "关键字段": _关键字段(scene)}
    steps = scene.get("steps")
    if not isinstance(steps, list):
        steps = scene.get("steps_text") or []
    for n in (2, 1):
        摘要["steps"] = [{"title": s.get("title", ""), "body": _截断(s.get("body"), 50)}
                         for s in steps[:n]]
        text = json.dumps(摘要, ensure_ascii=False, indent=1)
        if len(text.splitlines()) <= 20:
            return text, 相对
    摘要["steps"] = [{"title": s.get("title", ""), "body": _截断(s.get("body"), 50)}
                     for s in steps[:2]]
    return json.dumps(摘要, ensure_ascii=False, separators=(",", ":")), 相对


def _适配源码(信息: dict) -> str:
    模块名, 函数名 = 信息["适配器"].split(".", 1)
    module = importlib.import_module(模块名)
    fn = getattr(module, 函数名)
    return inspect.getsource(fn)


def _数学源码(信息: dict) -> str:
    文件 = 信息["文件"]
    技能文件 = next((f for f in 文件 if f.startswith("技能_")), "")
    核验文件 = next((f for f in 文件 if f.startswith("核验_")), "")
    片段 = []
    if 技能文件:
        模块 = importlib.import_module(技能文件.removesuffix(".py"))
        for 名 in ("抽取参数", "构建场景"):
            fn = getattr(模块, 名, None)
            if fn:
                片段.append(inspect.getsource(fn))
    if 核验文件:
        模块 = importlib.import_module(核验文件.removesuffix(".py"))
        fn = getattr(模块, "核验", None)
        if fn:
            片段.append(inspect.getsource(fn))
    return "\n\n".join(片段)


def _界面摘要(信息: dict) -> str:
    三维 = 信息["技能"] in 三维技能
    引擎 = "渲染_通用三维.py" if 三维 else "渲染_通用二维.py"
    return (
        "渲染_公共.py 关键函数：设计令牌CSS / 页面骨架 / 过程控件HTML / "
        "初始化过程 / 图元可见 / 裁剪折线。\n"
        "简略档一屏规则：html,body 高度 100%；.wrap 高 100vh；画布 flex 吃满；"
        ".过程控件 固定在画布下方；隐藏 .panel / .参数控件 / .主题按钮。\n"
        f"{引擎}：只读视图模型，按图元表绘制；新增图元要加独立函数并注册。\n"
        "不要改核验判断逻辑，不要改场景字段语义，不要引入第三方库。"
    )


def 生成上下文(信息: dict, 任务: str = "加图型") -> str:
    三维 = 信息["技能"] in 三维技能
    维度 = "三维" if 三维 else "二维"
    if 任务 == "加图型":
        标题 = f"# 任务：给{维度}图型写适配函数"
        要求 = f"# 输出要求：一个 ≤80 行的适配函数，返回{维度}视图模型 dict；不要写绘制逻辑"
    elif 任务 == "调数学":
        标题 = "# 任务：调数学 / 修核验"
        要求 = "# 输出要求：只改计算或核验逻辑；不改场景字段语义，不改渲染"
    else:
        标题 = "# 任务：改界面 / 样式"
        要求 = "# 输出要求：只改渲染公共层或引擎；不改核验与技能逻辑"

    图元表 = 视图模型模块.三维图元字段说明 if 三维 else 视图模型模块.图元字段说明
    字段行 = "\n".join(f"{k:<6} {v}" for k, v in 图元表.items())

    片段 = [标题, 要求, "",
            "## 1. 视图模型骨架",
            "def 空视图模型(标题: str, 宽: int = 900, 高: int = 560) -> dict",
            "字段：type / title / canvas{宽,高} / 坐标{x,y,等比例,网格} / 图元 / 面板 / 过程",
            "",
            f"## 2. {维度}图元类型与必填字段",
            字段行,
            "",
            "## 3. 过程字段（可选，仅当图形有过程时给）",
            '过程 = {总步数:int, 标签:str, 末标签:str, 模式:"步进"|"连续"}',
            "不给则该图为静态图，前端不生成播放控件。",
            "图元可用 出现{起,止} 控制出现时机；曲线可用 渐进:true 按进度裁剪。",
            ""]

    if 任务 == "加图型":
        辅助 = ("_骨架(标题,宽,高) / _说明(scene) / 求值(名称,u,v,参数) / 生成网格(名称,参数,u段,v段)"
                if 三维 else
                "_椭圆(cx,cy,rx,ry,n) / _箭头(x,y,dx,dy,色,宽) / _点(x,y,标签,色,r) / "
                "_文字(x,y,内容,色,大小,对齐) / _散点(*点) / _出现(i,n) / "
                "_检查行(scene) / _说明(scene,字段) / _范围(点,兜底,边距) / _统一范围(xr,yr,等比例)")
        片段 += ["## 4. 最接近的现有示例",
                 f"# 来源：{信息['适配器']}", "```python", _适配源码(信息).rstrip(), "```",
                 f"# 辅助函数签名：{辅助}", ""]
    elif 任务 == "调数学":
        片段 += ["## 4. 目标技能的计算 / 核验源码",
                 "```python", _数学源码(信息).rstrip(), "```",
                 "", "还需读：" + "、".join(信息["文件"]), ""]
    else:
        片段 += ["## 4. 界面任务摘要", _界面摘要(信息), ""]

    scene_text, scene_path = _最小场景(信息)
    片段 += ["## 5. 最小场景 JSON",
             f"# 完整文件：{scene_path}", "```json", scene_text, "```", ""]

    行号 = _注册行号()
    模板 = (
        '"新图型": {\n'
        '    "名称": "新图型",\n'
        '    "场景类型": ["new_type"],\n'
        f'    "维度": {3 if 三维 else 2},\n'
        f'    "适配器": "适配_{维度}.适配_新图型",\n'
        f'    "引擎": "渲染_通用{维度}.{"渲染三维" if 三维 else "渲染视图"}",\n'
        '    "说明": "…",\n'
        "},"
    )
    片段 += ["## 6. 注册位置",
             f"智能体架构/图型注册表.py：图型表 字典结束于第 {行号} 行，在 图型表 中追加：",
             "```python", 模板, "```", ""]

    片段 += ["## 7. 验证命令",
             f"py 智能体架构\\渲染场景.py {scene_path}" if scene_path else "py 智能体架构\\渲染场景.py <场景.json>",
             "py 测试文件\\运行测试.py --快",
             "",
             "## 8. 禁止",
             "- 不要新建 渲染_XXX.py",
             "- 不要读 渲染_公共.py（除非任务是改界面）",
             "- 不要改动 核验_XXX.py 的判断逻辑",
             "- 不要引入第三方库；不要用自由文本表达式求值"]
    return "\n".join(片段) + "\n"


def _打印(信息: dict, 含旧渲染器: bool = False) -> None:
    if 信息.get("任务"):
        print(f"任务：{信息['任务']}（{信息.get('任务说明', '')}）")
    print(f"类别：{信息['类别']}")
    print(f"技能：{信息['技能']}")
    if 信息.get("示例函数"):
        print(f"示例函数：{信息['示例函数']}")
    print(f"分类索引：{信息['分类索引']}")
    print("只读这些文件（不要全仓搜索）：")
    for f in 信息["文件"]:
        print(f"  - 智能体架构/{f}")
    if 含旧渲染器:
        旧 = 信息.get("旧渲染器（默认不读）") or []
        if 旧:
            print("旧手写渲染器（仅调试精致档时读，不要改）：")
            for f in 旧:
                print(f"  - 智能体架构/{f}")
    print(f"适配器：{信息['适配器']}")
    print(f"引擎：{信息['引擎']}")
    if 信息.get("不列"):
        print("不要读：" + "、".join(信息["不列"]))
    print(f"说明：{信息['说明']}")
    print("提示：不要新建 渲染_XXX.py；优先只写 JSON 或 ≤80 行适配函数。")


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not argv:
        print("用法：py 查文件.py \"请求\" [--任务 加图型|调数学|改界面] [--上下文] [--json]")
        print("  或：py 查文件.py --类型 scene_type [--任务 ...]")
        print("可选类别：")
        for 项 in 分类清单():
            print(f"  - {项['类别']}（{项['分类文件']}）")
        return 2

    as_json = "--json" in argv
    上下文 = "--上下文" in argv
    if 上下文 and as_json:
        print("--上下文 与 --json 不能同时使用")
        return 2
    含旧渲染器 = "--含旧渲染器" in argv
    任务 = None
    if "--任务" in argv:
        i = argv.index("--任务")
        if i + 1 >= len(argv):
            print("缺少 --任务 的值")
            return 2
        任务 = argv[i + 1]
        if 任务 not in 任务类型:
            print(f"未知任务类型：{任务!r}。可选：" + "、".join(任务类型))
            return 2
    if "--类型" in argv:
        i = argv.index("--类型")
        if i + 1 >= len(argv):
            print("缺少 --类型 的值")
            return 2
        信息 = 按场景类型(argv[i + 1])
        if not 信息:
            print(f"没有登记的场景类型：{argv[i + 1]}")
            return 1
    else:
        片段 = []
        跳过 = False
        for a in argv:
            if 跳过:
                跳过 = False
                continue
            if a in ("--任务", "--类型"):
                跳过 = True
                continue
            if a.startswith("--"):
                continue
            片段.append(a)
        请求 = " ".join(片段)
        try:
            信息 = 查(请求)
        except 不支持请求 as exc:
            print(f"没有匹配到技能：{exc}")
            print("可选类别：")
            for 项 in 分类清单():
                print(f"  - {项['类别']}（{项['分类文件']}）")
            return 1

    if 任务:
        信息 = 按任务(信息["技能"], 任务)

    if 上下文:
        print(生成上下文(信息, 任务 or "加图型"), end="")
    elif as_json:
        输出 = dict(信息)
        if not 含旧渲染器:
            输出.pop("旧渲染器（默认不读）", None)
        print(json.dumps(输出, ensure_ascii=False, indent=2))
    else:
        _打印(信息, 含旧渲染器=含旧渲染器)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
