from __future__ import annotations

from typing import Any, Callable, Dict


def default_dispatch(message: Dict[str, Any]) -> None:
    stream = message.get("stream") or message.get("type")
    data = message.get("data")
    print(f"[{stream}] {data}")


__all__ = ["default_dispatch"]
