from __future__ import annotations

from typing import Any, Dict, Optional

from ..client import Client


class MarketAPI:
    def __init__(self, client: Client) -> None:
        self._c = client

    def list_markets(self) -> Any:
        return self._c._request("GET", "/api/v1/markets")

    def get_market(self, symbol: str) -> Any:
        return self._c._request("GET", "/api/v1/market", params={"symbol": symbol})

    def ticker(self, symbol: Optional[str] = None) -> Any:
        if symbol:
            return self._c._request("GET", "/api/v1/ticker", params={"symbol": symbol})
        return self._c._request("GET", "/api/v1/tickers")

    def depth(self, symbol: str, limit: int = 50) -> Any:
        return self._c._request("GET", "/api/v1/depth", params={"symbol": symbol, "limit": limit})

    def trades(self, symbol: str, limit: int = 50) -> Any:
        return self._c._request("GET", "/api/v1/trades", params={"symbol": symbol, "limit": limit})

    def trades_history(self, symbol: str, limit: int = 100, offset: int = 0) -> Any:
        return self._c._request(
            "GET",
            "/api/v1/trades/history",
            params={"symbol": symbol, "limit": limit, "offset": offset},
        )

    def klines(
        self,
        symbol: str,
        interval: str,
        *,
        startTime: Optional[int] = None,
        endTime: Optional[int] = None,
        priceType: Optional[str] = None,
    ) -> Any:
        params: Dict[str, Any] = {"symbol": symbol, "interval": interval}
        if startTime is not None:
            params["startTime"] = startTime
        if endTime is not None:
            params["endTime"] = endTime
        if priceType is not None:
            params["priceType"] = priceType
        return self._c._request("GET", "/api/v1/klines", params=params)

    def mark_prices(self, symbol: Optional[str] = None) -> Any:
        if symbol:
            return self._c._request("GET", "/api/v1/markPrices", params={"symbol": symbol})
        return self._c._request("GET", "/api/v1/markPrices")

    def open_interest(self, symbol: Optional[str] = None) -> Any:
        if symbol:
            return self._c._request("GET", "/api/v1/openInterest", params={"symbol": symbol})
        return self._c._request("GET", "/api/v1/openInterest")

    def funding_rates(self, symbol: str, limit: int = 100, offset: int = 0) -> Any:
        return self._c._request(
            "GET",
            "/api/v1/fundingRates",
            params={"symbol": symbol, "limit": limit, "offset": offset},
        )

    def status(self) -> Any:
        return self._c._request("GET", "/api/v1/status")

    def ping(self) -> Any:
        return self._c._request("GET", "/api/v1/ping")

    def time(self) -> Any:
        return self._c._request("GET", "/api/v1/time")
