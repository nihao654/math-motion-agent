"""场景级缓存：相同请求 + 参数 + 档位 + 引擎版本，直接复用 HTML / 场景 JSON。

缓存键必须包含引擎版本；改了渲染器却命中旧图是缓存设计最常见的坑。
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

from 配置 import 输出目录 as 默认输出目录

引擎版本 = "2.0"


def _归一化请求(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def 请求键(请求: str, 档位: str, 引擎版本号: str | None = None) -> str:
    """只按请求哈希的 L1 键：请求 → 参数是确定性映射，因此可以跳过抽参。"""
    payload = {
        "请求": _归一化请求(请求),
        "档位": 档位,
        "引擎版本": 引擎版本号 if 引擎版本号 is not None else 引擎版本,
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def 场景缓存键(请求: str, 参数: dict[str, Any], 档位: str, 引擎版本号: str | None = None) -> str:
    """归一化后哈希：请求 + 排序参数 + 档位 + 引擎版本。"""
    payload = {
        "请求": _归一化请求(请求),
        "参数": 参数,
        "档位": 档位,
        "引擎版本": 引擎版本号 if 引擎版本号 is not None else 引擎版本,
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def 缓存目录(目录: str | Path | None = None) -> Path:
    path = Path(目录) if 目录 else 默认输出目录 / "场景缓存"
    path.mkdir(parents=True, exist_ok=True)
    return path


def 读取(键: str, 目录: str | Path | None = None) -> tuple[str, dict[str, Any]] | None:
    path = 缓存目录(目录)
    html_path = path / f"{键}.html"
    scene_path = path / f"{键}.json"
    if not (html_path.exists() and scene_path.exists()):
        return None
    try:
        return html_path.read_text(encoding="utf-8"), json.loads(scene_path.read_text(encoding="utf-8"))
    except Exception:
        return None


def 写入(键: str, html: str, 场景: dict[str, Any], 目录: str | Path | None = None) -> None:
    path = 缓存目录(目录)
    (path / f"{键}.html").write_text(html, encoding="utf-8")
    (path / f"{键}.json").write_text(json.dumps(场景, ensure_ascii=False, indent=2), encoding="utf-8")
