from __future__ import annotations

from typing import Any, Dict, Optional

from ..client import Client
from ..constants import INSTRUCTION


class OrdersAPI:
    def __init__(self, client: Client) -> None:
        self._c = client

    def place(self, body: Dict[str, Any]) -> Any:
        return self._c._request(
            "POST",
            "/api/v1/order",
            json_body=body,
            instruction=INSTRUCTION["ORDER_EXECUTE"],
            auth=True,
        )

    def cancel(self, symbol: str, orderId: Optional[str] = None, clientOrderId: Optional[str] = None) -> Any:
        body: Dict[str, Any] = {"symbol": symbol}
        if orderId:
            body["orderId"] = orderId
        if clientOrderId:
            body["clientOrderId"] = clientOrderId
        return self._c._request(
            "DELETE",
            "/api/v1/order",
            json_body=body,
            instruction=INSTRUCTION["ORDER_CANCEL"],
            auth=True,
        )

    def batch(self, orders: list[Dict[str, Any]]) -> Any:
        return self._c._request(
            "POST",
            "/api/v1/orders",
            json_body={"orders": orders},
            instruction=INSTRUCTION["ORDER_BATCH"],
            auth=True,
        )

    def kill_all(self, symbol: Optional[str] = None, orderType: Optional[str] = None) -> Any:
        body: Dict[str, Any] = {}
        if symbol:
            body["symbol"] = symbol
        if orderType:
            body["orderType"] = orderType
        return self._c._request(
            "DELETE",
            "/api/v1/orders",
            json_body=body,
            instruction=INSTRUCTION["ORDER_CANCEL_ALL"],
            auth=True,
        )

    def query(self, symbol: str, orderId: Optional[str] = None, clientOrderId: Optional[str] = None) -> Any:
        params: Dict[str, Any] = {"symbol": symbol}
        if orderId:
            params["orderId"] = orderId
        if clientOrderId:
            # Some docs reference clientId; include both for compatibility
            params["clientOrderId"] = clientOrderId
            params["clientId"] = clientOrderId
        return self._c._request(
            "GET",
            "/api/v1/order",
            params=params,
            instruction=INSTRUCTION["ORDER_QUERY"],
            auth=True,
        )

    def list_open(self, symbol: str, marketType: Optional[str] = None) -> Any:
        params: Dict[str, Any] = {"symbol": symbol}
        if marketType:
            params["marketType"] = marketType
        return self._c._request(
            "GET",
            "/api/v1/orders",
            params=params,
            instruction=INSTRUCTION["ORDER_QUERY_ALL"],
            auth=True,
        )
