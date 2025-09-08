# Backpack Python Connector — Full Implementation Prompt (HTTP + WS, Packaging, TODOs)
**Audience:** GPT-5 Developer Agent  
**Last updated:** 2025-09-07 22:54 UTC  
**Goal:** Build a production-quality **pure HTTP** connector (no third‑party SDKs) for the **Backpack Exchange**, covering REST + WebSocket, with ED25519 signing, tests, docs, packaging, and CI.

---

## 0) Scope & Principles
- Support **Spot (long-only)** and **Perpetuals (bi‑directional)**.
- Cover **all endpoints needed for trading bots**: markets, tick sizes, tickers, depth, klines, mark prices, account, balances, **collateral (Auto‑Lend aware)**, borrow/lend positions, order lifecycle (place/cancel/query, batch/kill-all), histories (`/wapi`), positions, limits.
- WebSocket: public (ticker/depth/trades/mark) + private (order/position updates), **signed subscribe**.
- Authentication: **ED25519** signature with **instructioned signing string**.
- Observability: logging hooks; error classes; reasonable retries with jitter; simple rate-limit backoff.
- Deliverable: installable package (`pip install .`), typed Python 3.10+, docs, examples, CI, release flow.

> **Critical:** Backpack uses **ED25519** (not HMAC). Signature string is **NOT** `method+path+body`; instead it is `instruction=<X>&<sorted_params>&timestamp=<ms>&window=<ms>` (see §2).

---

## 1) Base URLs
- **REST base**: `https://api.backpack.exchange`
- **WebSocket base**: `wss://ws.backpack.exchange`

---

## 2) Auth & Signing (ED25519)
### Headers (case‑sensitive)
- `X-API-Key` — **base64** verifying (public) key.
- `X-Signature` — **base64** signature (ED25519 private key signs the string below).
- `X-Timestamp` — unix time **ms**.
- `X-Window` — ms receive window (e.g., `"5000"`, ≤ `60000`).

### Signature string (for **each** request)
1) Collect **params**: for GET, query params; for POST/DELETE, **JSON body** fields.  
2) Sort by **ASCII key**; encode as `k=v` joined by `&`. Booleans must be lowercase `true/false`.  
3) Build string:  
```
instruction=<INSTRUCTION>[&k1=v1&k2=v2...]&timestamp=<ts_ms>&window=<win_ms>
```
4) ED25519‑sign (32‑byte private seed) → base64 → put into `X-Signature`.

> If **no params**, sign only: `instruction=<INSTRUCTION>&timestamp=<ts>&window=<win>`.

### Private WS subscribe auth
Sign: `instruction=subscribe&timestamp=<ts>&window=<win>` and send:
```json
"signature": ["<base64 verifying key>", "<base64 signature>", "<timestamp_ms>", "<window_ms>"]
```

---

## 3) Public REST Endpoints (no auth)
> Implement as thin GET wrappers.

- `GET /api/v1/markets` — all markets, incl. filters: `filters.price.tickSize`, `filters.quantity.stepSize`, min/max.
- `GET /api/v1/market?symbol=<SYMBOL>` — single market.
- `GET /api/v1/ticker?symbol=<SYMBOL>` — 24h ticker. (also `GET /api/v1/tickers` for all)
- `GET /api/v1/depth?symbol=<SYMBOL>&limit=<n>` — order book.
- `GET /api/v1/trades?symbol=<SYMBOL>&limit=<n>` — recent trades.
- `GET /api/v1/trades/history?symbol=<SYMBOL>&limit=<n>&offset=<m>` — historical trades.
- `GET /api/v1/klines?symbol=<SYMBOL>&interval=<1m|...>&startTime=<sec>&endTime=<sec>&priceType=<Last|Index|Mark>`
- `GET /api/v1/markPrices[?symbol=<SYMBOL>]`
- `GET /api/v1/openInterest[?symbol=<SYMBOL>]`
- `GET /api/v1/fundingRates?symbol=<SYMBOL>&limit=<n>&offset=<m>`
- System: `GET /api/v1/status`, `GET /api/v1/ping`, `GET /api/v1/time`.

**Symbol format:** Use `ETH_USDC` / `ETH_USDC_PERP`. Provide `normalize_symbol("ETH/USDC") -> "ETH_USDC"`.

---

## 4) Private REST Endpoints (auth required)

### 4.1 Account / Capital / Limits
- **Account overview** — `GET /api/v1/account`  
  Instruction: `accountQuery`
- **Balances** — `GET /api/v1/capital`  
  Instruction: `balanceQuery`  
  > Might show `available=0` when **Auto‑Lend** is active (see 4.2).
- **Collateral (Auto‑Lend‑aware)** — `GET /api/v1/capital/collateral`  
  Instruction: `collateralQuery`  
  Returns account net metrics (`assetsValue`, `liabilitiesValue`, `netEquity`, `netEquityAvailable`, `marginFraction`)
  and per‑asset entries with **`lendQuantity`**, **`availableQuantity`**, `openOrderQuantity`, `collateralWeight` etc.  
  > Use this to compute **spendable** funds when balances show 0 due to Auto‑Lend.
- **Borrow/Lend positions** — `GET /api/v1/borrowLend/positions`  
  Instruction: `borrowLendPositionQuery`
- **Order limits** — `GET /api/v1/account/limits/order?symbol=<SYMBOL>&side=<Bid|Ask>&price=<p>&reduceOnly=<bool>&autoBorrow=<bool>&autoBorrowRepay=<bool>&autoLendRedeem=<bool>`  
  Instruction: `maxOrderQuantity`  
  > Use to confirm **auto‑redeem** behavior and **max orderable** size.
- **Borrow limits** — `GET /api/v1/account/limits/borrow?symbol=<ASSET>`  
  Instruction: `maxBorrowQuantity`
- **Withdrawal limits** — `GET /api/v1/account/limits/withdrawal?symbol=<ASSET>&autoBorrow=<bool>&autoLendRedeem=<bool>`  
  Instruction: `maxWithdrawalQuantity`

### 4.2 Orders (Spot & Perp)
- **Create order** — `POST /api/v1/order`  
  Instruction: `orderExecute`  
  Body (common): `symbol`, `side` ("Bid"/"Ask"), `orderType` ("Limit"/"Market"), `price?`, `quantity?` or `quoteQuantity?`, `timeInForce` ("GTC"/"IOC"/"FOK"), `postOnly?`, `reduceOnly?`, `selfTradePrevention?`, optional trigger fields: `triggerPrice`, `triggerBy` ("LastPrice"/"MarkPrice"/"IndexPrice"), TP/SL fields.
- **Cancel one** — `DELETE /api/v1/order`  
  Instruction: `orderCancel`  
  Body: `{ "symbol": "<SYMBOL>", "orderId": "<string>" }` or `{ "symbol": "<SYMBOL>", "clientId": <uint32> }`
- **Batch create** — `POST /api/v1/orders`  
  Instruction: `orderExecute` (special **batch signing**: concatenate signed segments then append ts/window; implement helper).
- **Cancel ALL** — `DELETE /api/v1/orders`  
  Instruction: `orderCancelAll`  
  Body: `{ "symbol": "<SYMBOL>", "orderType?": "RestingLimitOrder" | "ConditionalOrder" }`
- **Get one open** — `GET /api/v1/order?symbol=<SYMBOL>&orderId=<id>` or `&clientId=<id>`  
  Instruction: `orderQuery`
- **List open** — `GET /api/v1/orders?symbol=<SYMBOL>&marketType=<SPOT|PERP>`  
  Instruction: `orderQueryAll`

### 4.3 Positions (Perp)
- **Open positions** — `GET /api/v1/position[?symbol=<SYMBOL>]`  
  Instruction: `positionQuery`

### 4.4 Histories (signed `/wapi`)
- **Order history** — `GET /wapi/v1/history/orders?symbol=<SYMBOL>&from=<ms>&to=<ms>&orderId=<id>`  
  Instruction: `orderHistoryQueryAll`
- **Fill history** — `GET /wapi/v1/history/fills?symbol=<SYMBOL>&from=<ms>&to=<ms>&fillType=<All|User>`  
  Instruction: `fillHistoryQueryAll`
- **Funding history** — `GET /wapi/v1/history/funding?symbol=<SYMBOL>&from=<ms>&to=<ms>`  
  Instruction: `fundingHistoryQueryAll`
- **Deposits** — `GET /wapi/v1/capital/deposits?from=<ms>&to=<ms>`  
  Instruction: `depositQueryAll`
- **Withdrawals** — `GET /wapi/v1/capital/withdrawals?from=<ms>&to=<ms>`  
  Instruction: `withdrawalQueryAll`
- **Deposit address** — `GET /wapi/v1/capital/deposit/address?blockchain=<name>`  
  Instruction: `depositAddressQuery`

---

## 5) WebSocket Streams
### Subscribe / Unsubscribe
```jsonc
// Public
{ "method": "SUBSCRIBE", "params": ["ticker.ETH_USDC", "depth.ETH_USDC", "trade.ETH_USDC"] }
{ "method": "UNSUBSCRIBE", "params": ["ticker.ETH_USDC"] }

// Private
{
  "method": "SUBSCRIBE",
  "params": ["account.orderUpdate", "account.positionUpdate"],
  "signature": ["<base64 verifying key>", "<base64 signature>", "<timestamp_ms>", "<window_ms>"]
}
```
**Common public stream names**: `ticker.<SYMBOL>`, `depth.<SYMBOL>`, `trade.<SYMBOL>`, `kline.<INTERVAL>.<SYMBOL>`, `markPrice.<SYMBOL>`, `openInterest.<SYMBOL>`  
**Private stream names**: `account.orderUpdate[.<SYMBOL>]`, `account.positionUpdate[.<SYMBOL>]`

**Behavior**: Send PONG to pings; implement reconnect/backoff; **re‑SUBSCRIBE** previous channels on reconnect.

---

## 6) Package Architecture (Python)
```
backpack_connector/
├── __init__.py              # exports: Client, __version__
├── client.py                # requests.Session + _request + sub-clients + WS accessor
├── auth.py                  # ED25519 signer; header builder
├── constants.py             # base URLs, instruction names, symbol helpers
├── http/
│   ├── account.py           # account/capital/collateral/limits
│   ├── market.py            # markets/ticker/depth/trades/klines/mark
│   ├── orders.py            # place/cancel/query/batch/kill-all
│   └── lending.py           # borrowLend positions/execute
├── ws/
│   ├── client.py            # asyncio websockets client (subscribe, reconnect)
│   ├── streams.py           # ticker/trade/depth/order/position handlers
│   └── handler.py           # dispatch {stream,data} messages
├── utils/
│   ├── logger.py            # logging setup
│   └── time.py              # now_ms(), ms↔datetime
└── tests/                   # pytest + VCR
```

### Implementation notes
- **Typing & dataclasses** for request/response payloads where stable; otherwise Dict[str, Any].
- **Decimal** for price/qty formatting; quantize to `tickSize`/`stepSize`.
- **Error model**: `APIError(status, message)`; map common HTTP codes; include raw response snippet.
- **Retries**: idempotent GETs and certain POSTs with exponential backoff + jitter; avoid retrying non‑transient errors (e.g., auth).
- **Clock**: ensure NTP; 401s can occur if `X-Timestamp` skew > window.

---

## 7) Auto‑Lend Handling (必做)
- Balances may show `available=0` while funds are auto‑lent.
- Use **`GET /api/v1/capital/collateral`** to determine per‑asset **`lendQuantity`** and **`availableQuantity`**, and account **`netEquityAvailable`**.
- For order sizing, consult **`/api/v1/account/limits/order`** with `autoLendRedeem=true/false` to see the **max orderable** size under auto‑redeem assumptions.
- For reporting, store `availableQuantity`, `lendQuantity`, `netEquity`, `netEquityAvailable`, `marginFraction` fields.

---

## 8) Testing Strategy
- **pytest** + **VCR.py** (record HTTP cassettes); mark private tests and skip if env keys missing.
- Unit tests:
  - auth: signature bytes vs known vectors; header names; boolean serialization.
  - constants: symbol normalization.
  - http: happy‑path and error paths (mock/ VCR).
  - ws: subscribe frames, reconnect, dispatch routing.
- Integration smoke tests (with tiny rate): `time`, `markets`, `ticker`, `capital`, `collateral`, `order limits`.
- Lint/type: `ruff` + `mypy` (strict optional where feasible).

---

## 9) Packaging & Distribution
### Files
- `pyproject.toml` (PEP 621) with `setuptools`/`hatchling`
- `README.md`, `LICENSE`, `CHANGELOG.md`
- `backpack_connector/__init__.py` → `__version__`
- `examples/` minimal scripts (balances, place/cancel, ws subscribe)

### Versioning & tags
- **SemVer**; bump via `tbump` or `hatch version`.
- Git tags: `v0.x.y`.

### Build & publish
```bash
python -m build
twine upload dist/*
```
or **GitHub Actions** workflow:
- Triggers on `push tags: v*`.
- Jobs: `lint` → `test` (with cassettes) → `build` → `publish` (PyPI API token).

### Install
```bash
pip install .
# or
pip install backpack-connector   # once released on PyPI
```

---

## 10) CLI Examples (optional but recommended)
- `bpx balances` → `/capital` + `/capital/collateral` merged view.
- `bpx limits --symbol ETH_USDC --side Bid --price 3500 --auto-lend-redeem`.
- `bpx order place --symbol ETH_USDC --side Bid --type Limit --qty 0.01 --price 3500`.
- `bpx order cancel --symbol ETH_USDC --order-id 1234`.
- `bpx ws watch --streams ticker.ETH_USDC,depth.ETH_USDC`.

Implement via `argparse` or `typer`; reuse Client.

---

## 11) Developer TODO (step‑by‑step)
1. **Scaffold package** structure (§6) with `pyproject.toml`, `README.md`, license.
2. **Auth**: ED25519 signer (base64 keys); boolean/param serialization; header builder.
3. **HTTP client**: `requests.Session` + `_request()`; `APIError`; timeouts; retries; logging.
4. **Public APIs** (§3): markets, ticker, depth, trades, klines, markPrices, OI, fundingRates, time/status/ping.
5. **Private APIs** (§4): account, capital, **collateral**, borrowLend positions, order limits; orders (place/cancel/batch/kill‑all/query); positions; histories (`/wapi`).
6. **WS client**: connect/subscribe/unsubscribe; **private signed subscribe**; listen loop; reconnect & re‑SUBSCRIBE; dispatch.
7. **Auto‑Lend logic** (§7): helper to compute spendable and expose it in responses.
8. **Tests** (§8): unit + VCR integration; CI matrix py3.10/3.11.
9. **Docs & Examples**: how‑to, auth guide, signing pitfalls (timestamp skew), symbol format.
10. **Release**: tag → Actions → PyPI; create GitHub Release with notes and example snippets.

---

## 12) Pitfalls & Checks
- Header names **exact**: `X-API-Key`, `X-Signature`, `X-Timestamp`, `X-Window`.
- Signature string order & casing; booleans **lowercase**.
- Batch order signing uses concatenated segments → implement dedicated helper.
- Respect `tickSize` / `stepSize` when submitting orders.
- NTP sync; `X-Timestamp` within `X-Window` or expect 401.
- Handle HTTP 429/5xx with capped backoff; do not retry non‑idempotent blindly.
- For private WS, **signature array** order must match: `[pubKeyB64, sigB64, ts, window]`.

---

## 13) Minimal Code Stubs (names only)
- `Auth.sign()` → returns `(sig_b64, ts_ms, window_str)`  
- `Client._request(method, path, params=None, json=None, instruction=None)`  
- `AccountAPI.get_balances()`, `.get_collateral()`, `.get_max_order_limit(...)`  
- `OrdersAPI.place_order(...)`, `.cancel_order(...)`, `.get_open_orders(...)`  
- `MarketAPI.get_ticker(...)`, `.get_order_book(...)`, `.get_recent_trades(...)`  
- `LendingAPI.get_positions(...)`  
- `WSClient.connect()`, `.subscribe(channels)`, `._listen_forever()`, `._reconnect_and_resubscribe()`, `._handle_message()`

---

**Deliver this connector as a clean, typed, tested library.** Keep the abstractions thin: HTTP methods closely mirror endpoints; higher‑level strategy logic belongs **outside** this package.