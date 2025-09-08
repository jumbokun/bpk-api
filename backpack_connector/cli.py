from __future__ import annotations

import asyncio
import json
import os
from typing import Optional

import typer
from dotenv import load_dotenv

from . import Client
from .constants import normalize_symbol
from .ws.client import WSClient


app = typer.Typer(add_completion=False, help="Backpack Exchange CLI")


def make_client(api_key: Optional[str] = None, secret: Optional[str] = None) -> Client:
    # Load env once
    load_dotenv(override=False)
    key = api_key or os.getenv("BACKPACK_API_KEY")
    sec = secret or os.getenv("BACKPACK_API_SECRET")
    return Client(key, sec)


# ---------- Public ----------
@app.command()
def time():
    """Server time (ms)."""
    c = make_client()
    typer.echo(c.market.time())


@app.command()
def markets():
    """List markets."""
    c = make_client()
    out = c.market.list_markets()
    typer.echo(json.dumps(out, indent=2))


@app.command()
def market(symbol: str):
    """Get single market."""
    c = make_client()
    out = c.market.get_market(normalize_symbol(symbol))
    typer.echo(json.dumps(out, indent=2))


@app.command()
def ticker(symbol: Optional[str] = typer.Option(None)):
    """Ticker for a symbol or all tickers."""
    c = make_client()
    sym = normalize_symbol(symbol) if symbol else None
    out = c.market.ticker(sym)
    typer.echo(json.dumps(out, indent=2))


@app.command()
def depth(symbol: str, limit: int = 50):
    c = make_client()
    out = c.market.depth(normalize_symbol(symbol), limit)
    typer.echo(json.dumps(out, indent=2))


@app.command("trades")
def trades_cmd(symbol: str, limit: int = 50):
    c = make_client()
    out = c.market.trades(normalize_symbol(symbol), limit)
    typer.echo(json.dumps(out, indent=2))


@app.command("trades-history")
def trades_history_cmd(symbol: str, limit: int = 100, offset: int = 0):
    c = make_client()
    out = c.market.trades_history(normalize_symbol(symbol), limit, offset)
    typer.echo(json.dumps(out, indent=2))


@app.command()
def klines(
    symbol: str,
    interval: str,
    start_time: Optional[int] = typer.Option(None, help="Start time (sec)"),
    end_time: Optional[int] = typer.Option(None, help="End time (sec)"),
    price_type: Optional[str] = typer.Option(None, help="Last|Index|Mark"),
):
    c = make_client()
    out = c.market.klines(
        normalize_symbol(symbol),
        interval,
        startTime=start_time,
        endTime=end_time,
        priceType=price_type,
    )
    typer.echo(json.dumps(out, indent=2))


@app.command("mark-prices")
def mark_prices(symbol: Optional[str] = None):
    c = make_client()
    out = c.market.mark_prices(normalize_symbol(symbol) if symbol else None)
    typer.echo(json.dumps(out, indent=2))


@app.command("open-interest")
def open_interest(symbol: Optional[str] = None):
    c = make_client()
    out = c.market.open_interest(normalize_symbol(symbol) if symbol else None)
    typer.echo(json.dumps(out, indent=2))


@app.command("funding-rates")
def funding_rates(symbol: str, limit: int = 100, offset: int = 0):
    c = make_client()
    out = c.market.funding_rates(normalize_symbol(symbol), limit, offset)
    typer.echo(json.dumps(out, indent=2))


# ---------- Private ----------
private = typer.Typer(help="Private API (requires API key)")
app.add_typer(private, name="private")


@private.command()
def account():
    c = make_client()
    out = c.account.account()
    typer.echo(json.dumps(out, indent=2))


@private.command()
def capital():
    c = make_client()
    out = c.account.capital()
    typer.echo(json.dumps(out, indent=2))


@private.command()
def collateral():
    c = make_client()
    out = c.account.collateral()
    typer.echo(json.dumps(out, indent=2))


@private.command("balances")
def balances():
    """Show balances including Auto-Lend by default."""
    c = make_client()
    out = c.account.balances()
    typer.echo(json.dumps(out, indent=2))


@private.command("borrowlend-positions")
def borrowlend_positions():
    c = make_client()
    out = c.account.borrow_lend_positions()
    typer.echo(json.dumps(out, indent=2))


limits = typer.Typer(help="Limits and capacities")
private.add_typer(limits, name="limits")


@limits.command("order")
def limits_order(
    symbol: str,
    side: str,
    price: float,
    reduce_only: bool = False,
    auto_borrow: bool = False,
    auto_borrow_repay: bool = False,
    auto_lend_redeem: bool = False,
):
    c = make_client()
    out = c.account.order_limits(
        symbol=normalize_symbol(symbol),
        side=side,
        price=price,
        reduceOnly=reduce_only,
        autoBorrow=auto_borrow,
        autoBorrowRepay=auto_borrow_repay,
        autoLendRedeem=auto_lend_redeem,
    )
    typer.echo(json.dumps(out, indent=2))


@limits.command("borrow")
def limits_borrow(symbol: str):
    c = make_client()
    out = c.account.borrow_limits(symbol=symbol.upper())
    typer.echo(json.dumps(out, indent=2))


@limits.command("withdrawal")
def limits_withdrawal(symbol: str, auto_borrow: bool = False, auto_lend_redeem: bool = False):
    c = make_client()
    out = c.account.withdrawal_limits(symbol=symbol.upper(), autoBorrow=auto_borrow, autoLendRedeem=auto_lend_redeem)
    typer.echo(json.dumps(out, indent=2))


orders = typer.Typer(help="Order lifecycle")
private.add_typer(orders, name="order")


@orders.command("place")
def order_place(body_json: str = typer.Option(..., help="JSON body for order")):
    """Place order. Pass raw JSON body to remain flexible.

    Example:
      bpx private order place --body-json '{"symbol":"ETH_USDC","side":"Bid","type":"Limit","quantity":"0.01","price":"3500"}'
    """
    c = make_client()
    body = json.loads(body_json)
    out = c.orders.place(body)
    typer.echo(json.dumps(out, indent=2))


@orders.command("cancel")
def order_cancel(symbol: str, order_id: Optional[str] = None, client_order_id: Optional[str] = None):
    c = make_client()
    out = c.orders.cancel(normalize_symbol(symbol), order_id, client_order_id)
    typer.echo(json.dumps(out, indent=2))


@orders.command("batch")
def order_batch(file: str = typer.Option(..., help="Path to JSON file with {\"orders\": [...]}")):
    c = make_client()
    with open(file, "r", encoding="utf-8") as f:
        data = json.load(f)
    orders = data["orders"] if isinstance(data, dict) else data
    out = c.orders.batch(orders)
    typer.echo(json.dumps(out, indent=2))


@orders.command("kill-all")
def order_kill_all(symbol: Optional[str] = None, order_type: Optional[str] = typer.Option(None, help="RestingLimitOrder|ConditionalOrder")):
    c = make_client()
    out = c.orders.kill_all(normalize_symbol(symbol) if symbol else None, orderType=order_type)
    typer.echo(json.dumps(out, indent=2))


@orders.command("query")
def order_query(symbol: str, order_id: Optional[str] = None, client_order_id: Optional[str] = None):
    c = make_client()
    out = c.orders.query(normalize_symbol(symbol), order_id, client_order_id)
    typer.echo(json.dumps(out, indent=2))


# Additional private helpers
@private.command("positions")
def positions(symbol: Optional[str] = None):
    c = make_client()
    out = c.positions.list(normalize_symbol(symbol) if symbol else None)
    typer.echo(json.dumps(out, indent=2))


history = typer.Typer(help="Signed WAPI histories")
private.add_typer(history, name="history")


@history.command("orders")
def hist_orders(symbol: str, from_ms: Optional[int] = None, to_ms: Optional[int] = None, order_id: Optional[str] = None):
    c = make_client()
    out = c.history.orders(symbol=normalize_symbol(symbol), from_ms=from_ms, to_ms=to_ms, orderId=order_id)
    typer.echo(json.dumps(out, indent=2))


@history.command("fills")
def hist_fills(symbol: str, from_ms: Optional[int] = None, to_ms: Optional[int] = None, fill_type: Optional[str] = None):
    c = make_client()
    out = c.history.fills(symbol=normalize_symbol(symbol), from_ms=from_ms, to_ms=to_ms, fillType=fill_type)
    typer.echo(json.dumps(out, indent=2))


@history.command("funding")
def hist_funding(symbol: str, from_ms: Optional[int] = None, to_ms: Optional[int] = None):
    c = make_client()
    out = c.history.funding(symbol=normalize_symbol(symbol), from_ms=from_ms, to_ms=to_ms)
    typer.echo(json.dumps(out, indent=2))


@history.command("deposits")
def hist_deposits(from_ms: Optional[int] = None, to_ms: Optional[int] = None):
    c = make_client()
    out = c.history.deposits(from_ms=from_ms, to_ms=to_ms)
    typer.echo(json.dumps(out, indent=2))


@history.command("withdrawals")
def hist_withdrawals(from_ms: Optional[int] = None, to_ms: Optional[int] = None):
    c = make_client()
    out = c.history.withdrawals(from_ms=from_ms, to_ms=to_ms)
    typer.echo(json.dumps(out, indent=2))


@history.command("deposit-address")
def deposit_address(blockchain: str):
    c = make_client()
    out = c.history.deposit_address(blockchain=blockchain)
    typer.echo(json.dumps(out, indent=2))


# ---------- WebSocket ----------
ws = typer.Typer(help="WebSocket utilities")
app.add_typer(ws, name="ws")


@ws.command("watch")
def ws_watch(streams: str = typer.Option(..., help="Comma-separated stream names")):
    """Watch WS streams, auto-signs subscribe if env keys present."""

    async def _run():
        load_dotenv(override=False)
        key = os.getenv("BACKPACK_API_KEY")
        sec = os.getenv("BACKPACK_API_SECRET")
        client = WSClient(api_key_b64=key, secret_b64=sec)

        async def handler(msg):
            print(json.dumps(msg, ensure_ascii=False))

        await client.connect()
        await client.subscribe([s.strip() for s in streams.split(",") if s.strip()])
        try:
            await client.recv_loop(handler)
        finally:
            await client.close()

    asyncio.run(_run())


# ---------- Interactive ----------
@app.command()
def interactive():
    """Interactive REPL-like helper."""
    c = make_client()
    typer.echo("Backpack interactive. Type 'help' or 'exit'.")
    while True:
        try:
            cmd = input("bpx> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not cmd:
            continue
        if cmd in {"exit", "quit"}:
            break
        if cmd == "help":
            print("Commands: time, markets, ticker SYMBOL, depth SYMBOL [LIMIT], account, capital, collateral")
            continue
        try:
            parts = cmd.split()
            if parts[0] == "time":
                print(c.market.time())
            elif parts[0] == "markets":
                print(json.dumps(c.market.list_markets(), indent=2))
            elif parts[0] == "ticker" and len(parts) >= 2:
                print(json.dumps(c.market.ticker(normalize_symbol(parts[1])), indent=2))
            elif parts[0] == "depth" and len(parts) >= 2:
                limit = int(parts[2]) if len(parts) >= 3 else 50
                print(json.dumps(c.market.depth(normalize_symbol(parts[1]), limit), indent=2))
            elif parts[0] == "account":
                print(json.dumps(c.account.account(), indent=2))
            elif parts[0] == "capital":
                print(json.dumps(c.account.capital(), indent=2))
            elif parts[0] == "collateral":
                print(json.dumps(c.account.collateral(), indent=2))
            else:
                print("Unknown command. Type 'help'.")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    app()
