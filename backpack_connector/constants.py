from __future__ import annotations

REST_BASE = "https://api.backpack.exchange"
WS_BASE = "wss://ws.backpack.exchange"

# Instruction names used for signing
INSTRUCTION = {
    "ACCOUNT_QUERY": "accountQuery",
    "BALANCE_QUERY": "balanceQuery",
    "COLLATERAL_QUERY": "collateralQuery",
    "BORROW_LEND_POSITIONS": "borrowLendPositionQuery",
    "MAX_ORDER_QUANTITY": "maxOrderQuantity",
    "MAX_BORROW_QUANTITY": "maxBorrowQuantity",
    "MAX_WITHDRAWAL_QUANTITY": "maxWithdrawalQuantity",
    "ORDER_EXECUTE": "orderExecute",
    "ORDER_CANCEL": "orderCancel",
    "ORDER_BATCH": "orderExecute",  # batch uses orderExecute with special signing per docs
    "ORDER_CANCEL_ALL": "orderCancelAll",
    "ORDER_QUERY": "orderQuery",
    "ORDER_QUERY_ALL": "orderQueryAll",
    "POSITION_QUERY": "positionQuery",
    # WAPI histories
    "ORDER_HISTORY_ALL": "orderHistoryQueryAll",
    "FILL_HISTORY_ALL": "fillHistoryQueryAll",
    "FUNDING_HISTORY_ALL": "fundingHistoryQueryAll",
    "DEPOSIT_HISTORY_ALL": "depositQueryAll",
    "WITHDRAWAL_HISTORY_ALL": "withdrawalQueryAll",
    "DEPOSIT_ADDRESS_QUERY": "depositAddressQuery",
    "HIST_TRADES": "historicalTradesQuery",
    "WS_SUBSCRIBE": "subscribe",
}


def normalize_symbol(symbol: str) -> str:
    """Normalize common formats like "ETH/USDC" or "ETH-USDC" to "ETH_USDC".

    Keeps existing "_PERP" suffix if present, and uppercases.
    """
    s = symbol.strip().upper().replace("-", "_").replace("/", "_")
    # Collapse multiple underscores
    while "__" in s:
        s = s.replace("__", "_")
    return s


__all__ = ["REST_BASE", "WS_BASE", "INSTRUCTION", "normalize_symbol"]
