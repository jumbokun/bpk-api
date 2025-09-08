from __future__ import annotations

from typing import Any, Callable, Dict


class Handler:
    def __init__(self) -> None:
        self._routes: Dict[str, Callable[[Dict[str, Any]], None]] = {}

    def on(self, stream: str, func: Callable[[Dict[str, Any]], None]) -> None:
        self._routes[stream] = func

    def handle(self, message: Dict[str, Any]) -> None:
        stream = message.get("stream") or message.get("type")
        if stream in self._routes:
            self._routes[stream](message)
        elif "data" in message:
            # Fallback print
            pass


__all__ = ["Handler"]
