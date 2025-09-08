# Backpack Connector (Python)

[Donate / 支持作者](http://buymeacoffee.com/jumbokun)

中文文档: 请查看 `README.zh-CN.md`（见本仓库根目录）。

Prompt: 本项目严格依据 `backpack_python_connector_prompt.md` 实施与扩展（见根目录，强烈建议先阅读以理解签名与接口约定）。

Pure HTTP/WebSocket connector for Backpack Exchange with ED25519 auth.

## Install

- Local: `pip install .`
  - Optional: `pip install .[dev]` if you add test extras later

## Usage

- Public endpoints:
```
from backpack_connector import Client
c = Client()
print(c.market.time())
print(len(c.market.list_markets()))
```

- Private endpoints (set env with base64 keys):
```
export BACKPACK_API_KEY=...    # base64 verifying key
export BACKPACK_API_SECRET=... # base64 32-byte seed
python examples/private_balances.py
```

## CLI

- Create `.env` from sample and fill keys:
```
cp .env.sample .env
```

- Install and run CLI:
```
pip install .
bpx time
bpx markets
bpx market --symbol ETH_USDC
bpx ticker --symbol SOL_USDC
bpx depth --symbol SOL_USDC --limit 5

# Private
bpx private account
bpx private capital
bpx private collateral
bpx private balances   # Auto-Lend aware totals by default
bpx private limits order --symbol ETH_USDC --side Bid --price 3500 --auto-lend-redeem
bpx private order place --body-json '{"symbol":"ETH_USDC","side":"Bid","type":"Limit","quantity":"0.01","price":"3500"}'
bpx private order cancel --symbol ETH_USDC --client-order-id myId
bpx private order kill-all --symbol ETH_USDC --order-type RestingLimitOrder
bpx private order query --symbol ETH_USDC --client-order-id myId
bpx private positions --symbol ETH_USDC_PERP
bpx private history orders --symbol ETH_USDC --from-ms 1720000000000 --to-ms 1750000000000
bpx private history fills --symbol ETH_USDC
bpx private history funding --symbol ETH_USDC_PERP
bpx private history deposits
bpx private history withdrawals
bpx private history deposit-address --blockchain Solana

# WebSocket
bpx ws watch --streams ticker.ETH_USDC,depth.ETH_USDC
```

## Project Prompt (Important)
- We followed the detailed build spec in `backpack_python_connector_prompt.md` to implement:
  - ED25519 instruction-based signing
  - Public + Private REST (incl. WAPI histories)
  - WebSocket with signed subscribe & reconnect
  - Auto-Lend-aware balances (see `bpx private balances`)
- Read that prompt for the full scope, behavior and TODOs.

## Notes
- Signs per-instruction string: `instruction=<X>&[k=v...]&timestamp=<ms>&window=<ms>`.
- For GET, signs query params; for POST/DELETE, signs JSON body.
- WebSocket supports (optional) signed subscribe.
 - `balances` merges `/capital` and `/capital/collateral` so totals include Auto‑Lend (`lendQuantity`).

## Donate
If this saved you time, consider a coffee: http://buymeacoffee.com/jumbokun
