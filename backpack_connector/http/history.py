from __future__ import annotations

from typing import Any, Dict, Optional

from ..client import Client
from ..constants import INSTRUCTION


class HistoryAPI:
    def __init__(self, client: Client) -> None:
        self._c = client

    def orders(self, *, symbol: str, from_ms: Optional[int] = None, to_ms: Optional[int] = None, orderId: Optional[str] = None) -> Any:
        params: Dict[str, Any] = {"symbol": symbol}
        if from_ms is not None:
            params["from"] = from_ms
        if to_ms is not None:
            params["to"] = to_ms
        if orderId is not None:
            params["orderId"] = orderId
        return self._c._request(
            "GET",
            "/wapi/v1/history/orders",
            params=params,
            instruction=INSTRUCTION["ORDER_HISTORY_ALL"],
            auth=True,
        )

    def fills(self, *, symbol: str, from_ms: Optional[int] = None, to_ms: Optional[int] = None, fillType: Optional[str] = None) -> Any:
        params: Dict[str, Any] = {"symbol": symbol}
        if from_ms is not None:
            params["from"] = from_ms
        if to_ms is not None:
            params["to"] = to_ms
        if fillType is not None:
            params["fillType"] = fillType
        return self._c._request(
            "GET",
            "/wapi/v1/history/fills",
            params=params,
            instruction=INSTRUCTION["FILL_HISTORY_ALL"],
            auth=True,
        )

    def funding(self, *, symbol: str, from_ms: Optional[int] = None, to_ms: Optional[int] = None) -> Any:
        params: Dict[str, Any] = {"symbol": symbol}
        if from_ms is not None:
            params["from"] = from_ms
        if to_ms is not None:
            params["to"] = to_ms
        return self._c._request(
            "GET",
            "/wapi/v1/history/funding",
            params=params,
            instruction=INSTRUCTION["FUNDING_HISTORY_ALL"],
            auth=True,
        )

    def deposits(self, *, from_ms: Optional[int] = None, to_ms: Optional[int] = None) -> Any:
        params: Dict[str, Any] = {}
        if from_ms is not None:
            params["from"] = from_ms
        if to_ms is not None:
            params["to"] = to_ms
        return self._c._request(
            "GET",
            "/wapi/v1/capital/deposits",
            params=params,
            instruction=INSTRUCTION["DEPOSIT_HISTORY_ALL"],
            auth=True,
        )

    def withdrawals(self, *, from_ms: Optional[int] = None, to_ms: Optional[int] = None) -> Any:
        params: Dict[str, Any] = {}
        if from_ms is not None:
            params["from"] = from_ms
        if to_ms is not None:
            params["to"] = to_ms
        return self._c._request(
            "GET",
            "/wapi/v1/capital/withdrawals",
            params=params,
            instruction=INSTRUCTION["WITHDRAWAL_HISTORY_ALL"],
            auth=True,
        )

    def deposit_address(self, *, blockchain: str) -> Any:
        params: Dict[str, Any] = {"blockchain": blockchain}
        return self._c._request(
            "GET",
            "/wapi/v1/capital/deposit/address",
            params=params,
            instruction=INSTRUCTION["DEPOSIT_ADDRESS_QUERY"],
            auth=True,
        )


__all__ = ["HistoryAPI"]
