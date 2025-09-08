from __future__ import annotations

from typing import Any, Optional

from ..client import Client
from ..constants import INSTRUCTION


class PositionsAPI:
    def __init__(self, client: Client) -> None:
        self._c = client

    def list(self, symbol: Optional[str] = None) -> Any:
        params = {"symbol": symbol} if symbol else None
        return self._c._request(
            "GET",
            "/api/v1/position",
            params=params,
            instruction=INSTRUCTION["POSITION_QUERY"],
            auth=True,
        )


__all__ = ["PositionsAPI"]
