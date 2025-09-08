from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional

import requests

from .auth import build_auth_headers
from .constants import REST_BASE
from .utils.logger import get_logger


class APIError(Exception):
    def __init__(self, status: int, message: str, body: Optional[str] = None):
        super().__init__(f"HTTP {status}: {message}")
        self.status = status
        self.body = body


@dataclass
class ClientConfig:
    base_url: str = REST_BASE
    timeout: int = 20
    window_ms: int = 5000
    retries: int = 2


class Client:
    """Backpack HTTP client.

    Usage:
        client = Client(api_key_b64, secret_b64)
        client.market.list_markets()
    """

    def __init__(
        self,
        api_key_b64: str | None = None,
        secret_b64: str | None = None,
        *,
        config: ClientConfig | None = None,
        session: requests.Session | None = None,
    ) -> None:
        self.api_key_b64 = api_key_b64
        self.secret_b64 = secret_b64
        self.config = config or ClientConfig()
        self.session = session or requests.Session()
        self.log = get_logger(self.__class__.__name__)

        # Sub-clients (initialized lazily to avoid circular imports)
        from .http.market import MarketAPI
        from .http.account import AccountAPI
        from .http.orders import OrdersAPI
        from .http.positions import PositionsAPI
        from .http.history import HistoryAPI

        self.market = MarketAPI(self)
        self.account = AccountAPI(self)
        self.orders = OrdersAPI(self)
        self.positions = PositionsAPI(self)
        self.history = HistoryAPI(self)

    # Low-level request
    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json_body: Mapping[str, Any] | None = None,
        instruction: str | None = None,
        auth: bool = False,
    ) -> Any:
        url = f"{self.config.base_url}{path}"
        headers: Dict[str, str] = {"Accept": "application/json"}

        # Auth headers if needed
        if auth:
            if not (self.api_key_b64 and self.secret_b64 and instruction):
                raise ValueError("Auth requested but api_key, secret, or instruction missing")
            # For GET use params; for POST/DELETE use json body
            sign_params = params if method.upper() == "GET" else (json_body or {})
            headers.update(
                build_auth_headers(
                    self.api_key_b64,
                    self.secret_b64,
                    instruction,
                    sign_params,
                    window_ms=self.config.window_ms,
                )
            )

        # Simple retries for GET
        attempt = 0
        while True:
            attempt += 1
            try:
                resp = self.session.request(
                    method,
                    url,
                    params=params if method.upper() == "GET" else None,
                    json=json_body if method.upper() != "GET" else None,
                    timeout=self.config.timeout,
                    headers=headers,
                )
            except requests.RequestException as e:
                if attempt <= self.config.retries and method.upper() == "GET":
                    backoff = min(2 ** attempt, 5)
                    self.log.warning(f"Request error {e}, retrying in {backoff}s")
                    time.sleep(backoff)
                    continue
                raise

            if resp.status_code >= 400:
                snippet = None
                try:
                    snippet = resp.text[:500]
                    msg = snippet
                    # Attempt structured error
                    data = resp.json()
                    if isinstance(data, dict) and "message" in data:
                        msg = data["message"]
                except Exception:
                    msg = resp.reason
                raise APIError(resp.status_code, msg, snippet)

            if resp.headers.get("Content-Type", "").startswith("application/json"):
                return resp.json()
            return resp.text


__all__ = ["Client", "ClientConfig", "APIError"]
