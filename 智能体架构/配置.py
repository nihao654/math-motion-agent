"""全局配置：目录、主题、核验状态。"""
from __future__ import annotations

from pathlib import Path

# 本文件位于 智能体架构/ 内，输出目录仍放在项目根目录的 输出/
根目录 = Path(__file__).resolve().parent.parent
输出目录 = 根目录 / "输出"
输出目录.mkdir(parents=True, exist_ok=True)

# 三个技能的输出文件名（中文命名）
输出文件 = {
    "线性变换": "线性变换演示.html",
    "拓扑曲面": "拓扑曲面演示.html",
    "微分几何": "微分几何演示.html",
    "黎曼几何": "黎曼几何演示.html",
    "最优化FONC": "index.html",
    "水平集": "水平集.html",
    "最速下降": "最速下降.html",
    "牛顿法": "牛顿法.html",
}

场景文件 = {
    "线性变换": "线性变换场景.json",
    "拓扑曲面": "拓扑曲面场景.json",
    "微分几何": "微分几何场景.json",
    "黎曼几何": "黎曼几何场景.json",
    "最优化FONC": "场景.json",
    "水平集": "水平集场景.json",
    "最速下降": "最速下降场景.json",
    "牛顿法": "牛顿法场景.json",
}

状态_已核验 = "已核验"
状态_数值核验 = "数值核验"
状态_待人工复核 = "待人工复核"
状态_失败 = "失败"

主题映射 = {
    "暗色": "dark",
    "深色": "dark",
    "亮色": "light",
    "浅色": "light",
}

默认主题 = "light"
最大修复次数 = 2


def 识别渲染档位(请求: str) -> str:
    """默认精致；只有用户明确说“简略/快速/简单/轻量”时才用简略。"""
    text = 请求 or ""
    if any(词 in text for 词 in ("简略", "快速", "简单", "轻量")):
        return "简略"
    return "精致"
