"""模型客户端：模型只负责“选技能/填参数/写解说”，不负责画图。

没有 API key 时自动使用模拟模型；有 key 时可接任何兼容
/chat/completions 的服务。模型输出必须经过场景协议校验。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


class 模型错误(RuntimeError):
    pass


def _读取JSON(text: str) -> Any:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start = min([i for i in (text.find("{"), text.find("[")) if i >= 0], default=-1)
    if start < 0:
        raise 模型错误(f"模型返回中没有 JSON：{text[:200]}")
    end = max(text.rfind("}"), text.rfind("]"))
    if end <= start:
        raise 模型错误("模型返回的 JSON 不完整")
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError as exc:
        raise 模型错误(f"JSON 解析失败：{exc}") from exc


class 智能模型:
    是否真实 = False
    名称 = "模拟模型"
    最近用量: dict[str, Any] | None = None

    def 生成JSON(self, 提示词: str, 名称: str = "json") -> Any:
        return {}

    def 选择技能(self, 请求: str) -> str | None:
        return None

    def 抽取参数(self, 请求: str, 技能: str) -> dict[str, Any] | None:
        return None


class 模拟模型(智能模型):
    """无 API key 时的确定性替身。

    它不编造型号答案；路由和参数由技能自己的规则完成。
    """

    是否真实 = False
    名称 = "模拟模型"

    def 生成JSON(self, 提示词: str, 名称: str = "json") -> Any:
        return {"items": [], "note": "模拟模型不生成自由内容"}


class 兼容大模型(智能模型):
    是否真实 = True

    def __init__(self, 地址: str, 密钥: str, 模型名: str, 超时: int = 90, 最大输出: int = 800):
        self.地址 = 地址.rstrip("/") + "/chat/completions"
        self.密钥 = 密钥
        self.模型名 = 模型名
        self.超时 = 超时
        self.最大输出 = 最大输出
        self.名称 = 模型名
        self.最近用量: dict[str, Any] | None = None

    def _请求(self, payload: dict[str, Any]) -> dict[str, Any]:
        request = urllib.request.Request(
            self.地址,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.密钥}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.超时) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise 模型错误(f"模型接口 HTTP {exc.code}：{body[:500]}") from exc
        except urllib.error.URLError as exc:
            raise 模型错误(f"无法连接模型接口：{exc.reason}") from exc

    def 生成JSON(self, 提示词: str, 名称: str = "json") -> Any:
        payload = {
            "model": self.模型名,
            "messages": [
                {"role": "system",
                 "content": "你是数学场景编译器。只输出合法 JSON，不输出代码围栏或解释。"},
                {"role": "user", "content": 提示词},
            ],
            "temperature": 0,
            "max_tokens": self.最大输出,
        }
        data = self._请求(payload)
        usage = data.get("usage") if isinstance(data, dict) else None
        if isinstance(usage, dict):
            self.最近用量 = {
                "输入token": usage.get("prompt_tokens"),
                "输出token": usage.get("completion_tokens"),
                "总token": usage.get("total_tokens"),
            }
        else:
            self.最近用量 = None
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise 模型错误(f"模型返回结构异常：{str(data)[:300]}") from exc
        if isinstance(content, list):
            content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
        return _读取JSON(content)


class 缓存模型(智能模型):
    def __init__(self, 内部: 智能模型, 缓存目录: Path):
        self.内部 = 内部
        self.缓存目录 = Path(缓存目录)
        self.缓存目录.mkdir(parents=True, exist_ok=True)
        self.是否真实 = 内部.是否真实
        self.名称 = 内部.名称
        self.最近用量 = getattr(内部, "最近用量", None)

    def 生成JSON(self, 提示词: str, 名称: str = "json") -> Any:
        key = hashlib.sha256(f"{名称}\n{提示词}".encode("utf-8")).hexdigest()
        path = self.缓存目录 / f"{key}.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        result = self.内部.生成JSON(提示词, 名称)
        self.最近用量 = getattr(self.内部, "最近用量", None)
        path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        return result


def 项目根目录() -> Path:
    """本文件位于 智能体架构/ 内，项目根目录是它的上一级。"""
    return Path(__file__).resolve().parent.parent


def 载入环境文件(path: Path | None = None) -> None:
    path = path or 项目根目录() / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def 获取模型(缓存目录: Path | None = None) -> 智能模型:
    载入环境文件()
    密钥 = os.environ.get("LLM_API_KEY", "").strip()
    模型名 = os.environ.get("LLM_MODEL", "").strip()
    地址 = os.environ.get("LLM_BASE_URL", "").strip() or "https://api.openai.com/v1"
    if not 密钥 or not 模型名:
        return 模拟模型()
    inner = 兼容大模型(地址, 密钥, 模型名)
    if 缓存目录 is None:
        缓存目录 = 项目根目录() / "输出" / "模型缓存"
    return 缓存模型(inner, 缓存目录)
