"""数据模型：核验项、核验报告、运行轨迹、智能体结果。

所有模块只依赖标准库，避免为了一个演示引入重型框架。
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any


def 现在() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class 核验项:
    名称: str
    表达式: str
    值: Any
    状态: str
    说明: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class 核验报告:
    项目: list[核验项] = field(default_factory=list)
    警告: list[str] = field(default_factory=list)

    @property
    def 总体状态(self) -> str:
        statuses = [x.状态 for x in self.项目]
        if "失败" in statuses:
            return "失败"
        if "待人工复核" in statuses:
            return "待人工复核"
        if "数值核验" in statuses:
            return "数值核验"
        if statuses:
            return "已核验"
        return "待人工复核"

    @property
    def 是否通过(self) -> bool:
        return self.总体状态 != "失败"

    def to_dict(self) -> dict[str, Any]:
        return {
            "总体状态": self.总体状态,
            "项目": [x.to_dict() for x in self.项目],
            "警告": self.警告,
        }


@dataclass
class 轨迹事件:
    步骤: str
    动作: str
    输入: dict[str, Any] = field(default_factory=dict)
    输出: dict[str, Any] = field(default_factory=dict)
    状态: str = "成功"
    说明: str = ""
    时间: str = field(default_factory=现在)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class 智能体结果:
    请求: str
    技能名: str
    技能编号: str
    参数: dict[str, Any]
    场景: dict[str, Any]
    核验: 核验报告
    轨迹: list[轨迹事件]
    网页路径: str = ""
    场景路径: str = ""
    记录路径: str = ""
    警告: list[str] = field(default_factory=list)
    token用量: dict[str, Any] | None = None
    渲染档位: str = "简略"
    命中缓存: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "请求": self.请求,
            "技能名": self.技能名,
            "技能编号": self.技能编号,
            "参数": self.参数,
            "场景类型": self.场景.get("type"),
            "核验": self.核验.to_dict(),
            "轨迹": [x.to_dict() for x in self.轨迹],
            "网页路径": self.网页路径,
            "场景路径": self.场景路径,
            "记录路径": self.记录路径,
            "警告": self.警告,
            "token用量": self.token用量,
            "渲染档位": self.渲染档位,
            "命中缓存": self.命中缓存,
        }
