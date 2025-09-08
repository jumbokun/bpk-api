from __future__ import annotations

from typing import Any, Dict, Optional, List
from decimal import Decimal

from ..client import Client
from ..constants import INSTRUCTION


class AccountAPI:
    def __init__(self, client: Client) -> None:
        self._c = client

    def account(self) -> Any:
        return self._c._request(
            "GET",
            "/api/v1/account",
            instruction=INSTRUCTION["ACCOUNT_QUERY"],
            auth=True,
        )

    def capital(self) -> Any:
        return self._c._request(
            "GET", "/api/v1/capital", instruction=INSTRUCTION["BALANCE_QUERY"], auth=True
        )

    def collateral(self) -> Any:
        return self._c._request(
            "GET",
            "/api/v1/capital/collateral",
            instruction=INSTRUCTION["COLLATERAL_QUERY"],
            auth=True,
        )

    def borrow_lend_positions(self) -> Any:
        return self._c._request(
            "GET",
            "/api/v1/borrowLend/positions",
            instruction=INSTRUCTION["BORROW_LEND_POSITIONS"],
            auth=True,
        )

    def order_limits(
        self,
        *,
        symbol: str,
        side: str,
        price: str | float,
        reduceOnly: bool = False,
        autoBorrow: bool = False,
        autoBorrowRepay: bool = False,
        autoLendRedeem: bool = False,
    ) -> Any:
        params = {
            "symbol": symbol,
            "side": side,
            "price": price,
            "reduceOnly": reduceOnly,
            "autoBorrow": autoBorrow,
            "autoBorrowRepay": autoBorrowRepay,
            "autoLendRedeem": autoLendRedeem,
        }
        return self._c._request(
            "GET",
            "/api/v1/account/limits/order",
            params=params,
            instruction=INSTRUCTION["MAX_ORDER_QUANTITY"],
            auth=True,
        )

    def borrow_limits(self, *, symbol: str) -> Any:
        return self._c._request(
            "GET",
            "/api/v1/account/limits/borrow",
            params={"symbol": symbol},
            instruction=INSTRUCTION["MAX_BORROW_QUANTITY"],
            auth=True,
        )

    def withdrawal_limits(self, *, symbol: str, autoBorrow: bool = False, autoLendRedeem: bool = False) -> Any:
        params = {"symbol": symbol, "autoBorrow": autoBorrow, "autoLendRedeem": autoLendRedeem}
        return self._c._request(
            "GET",
            "/api/v1/account/limits/withdrawal",
            params=params,
            instruction=INSTRUCTION["MAX_WITHDRAWAL_QUANTITY"],
            auth=True,
        )

    # -------- Auto-Lend aware balances view --------
    def balances(self) -> Dict[str, Any]:
        """Return balances including Auto-Lend funds by default.

        Merges `/api/v1/capital/collateral` with `/api/v1/capital` to expose per-asset
        totals that include `lendQuantity`.

        Returns JSON-serializable dict:
        {
            "account": {"netEquity": str, "netEquityAvailable": str, "marginFraction": str},
            "assets": [
                {"symbol": str, "available": str, "lend": str, "total": str,
                 "openOrder": str, "collateralWeight": str}
            ]
        }
        """
        col = self.collateral()
        # Try to load capital too, but collateral should be sufficient for totals
        try:
            cap = self.capital()
        except Exception:
            cap = None

        assets: List[Dict[str, Any]] = []
        # collateral response shape: account metrics + per-asset entries
        col_assets = col.get("assets") if isinstance(col, dict) else None
        if isinstance(col_assets, list):
            for a in col_assets:
                sym = a.get("symbol") or a.get("asset") or a.get("currency")
                avail = Decimal(str(a.get("availableQuantity", "0")))
                lend = Decimal(str(a.get("lendQuantity", "0")))
                open_ord = Decimal(str(a.get("openOrderQuantity", "0")))
                weight = a.get("collateralWeight")
                total = avail + lend
                assets.append({
                    "symbol": sym,
                    "available": str(avail.normalize()),
                    "lend": str(lend.normalize()),
                    "total": str(total.normalize()),
                    "openOrder": str(open_ord.normalize()),
                    "collateralWeight": str(weight) if weight is not None else None,
                })
        else:
            # Fallback to capital only
            if isinstance(cap, dict) and isinstance(cap.get("assets"), list):
                for a in cap["assets"]:
                    sym = a.get("symbol") or a.get("asset")
                    avail = Decimal(str(a.get("available", a.get("free", "0"))))
                    total = Decimal(str(a.get("total", a.get("balance", "0"))))
                    lend = total - avail
                    assets.append({
                        "symbol": sym,
                        "available": str(avail.normalize()),
                        "lend": str(lend.normalize()),
                        "total": str(total.normalize()),
                        "openOrder": None,
                        "collateralWeight": None,
                    })

        account_metrics = {
            k: (str(Decimal(str(col.get(k))).normalize()) if col.get(k) is not None else None)
            for k in ("netEquity", "netEquityAvailable", "marginFraction")
        } if isinstance(col, dict) else {"netEquity": None, "netEquityAvailable": None, "marginFraction": None}

        return {"account": account_metrics, "assets": assets}
