from __future__ import annotations

from typing import Any

from ..client import Client
from ..constants import INSTRUCTION


class LendingAPI:
    def __init__(self, client: Client) -> None:
        self._c = client

    def positions(self) -> Any:
        return self._c._request(
            "GET",
            "/api/v1/borrowLend/positions",
            instruction=INSTRUCTION["BORROW_LEND_POSITIONS"],
            auth=True,
        )
