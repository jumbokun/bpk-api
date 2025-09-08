# Backpack 交易所连接器（Python）

[打赏 / 请我喝咖啡](http://buymeacoffee.com/jumbokun)

本项目是 Backpack 交易所的纯 HTTP / WebSocket 连接器，采用 ED25519 签名（不依赖第三方交易所 SDK）。

强烈建议先阅读根目录的 `backpack_python_connector_prompt.md`，本实现严格依照该 Prompt 的约束（签名方式、指令名称、接口范围、WS 订阅、Auto‑Lend 行为、测试与打包等）。

## 安装

- 本地安装：
```
pip install .
```
- （可选）开发环境：
```
pip install -e .
```
- 复制环境变量样例并填写：
```
cp .env.sample .env
# 填写 BACKPACK_API_KEY / BACKPACK_API_SECRET（Base64）
```

## 快速使用

- 公共接口：
```
from backpack_connector import Client
c = Client()
print(c.market.time())
print(len(c.market.list_markets()))
```

- 私有接口（需 .env 中配置密钥）：
```
from backpack_connector import Client
c = Client()
print(c.account.account())
print(c.account.collateral())  # Auto-Lend 相关指标
```

## CLI（命令行）

- 安装后会提供 `bpx` 命令：
```
# 公共
bpx time
bpx markets
bpx market --symbol ETH_USDC
bpx depth --symbol SOL_USDC --limit 5

# 私有
bpx private account
bpx private capital
bpx private collateral
bpx private balances   # 默认统计含 Auto‑Lend 资金（lendQuantity）

# 限额
bpx private limits order --symbol ETH_USDC --side Bid --price 3500 --auto-lend-redeem

# 下单/撤单
bpx private order place --body-json '{"symbol":"ETH_USDC","side":"Bid","type":"Limit","quantity":"0.01","price":"3500"}'

# 历史（WAPI，需签名）
bpx private history orders --symbol ETH_USDC
bpx private history fills --symbol ETH_USDC

# WebSocket
bpx ws watch --streams ticker.ETH_USDC,depth.ETH_USDC
```

## Auto‑Lend 余额说明

Backpack 可能将资金全部 Auto‑Lend（出借），导致 `/capital` 显示 available=0，但实际可用。为此：
- `bpx private balances`（或 `AccountAPI.balances()`）会合并 `/capital/collateral` 的 `lendQuantity` 与 `availableQuantity`，给出「总余额 = 可用 + 出借」。
- 同时返回 `netEquity`、`netEquityAvailable`、`marginFraction` 等账户指标。

## 主要能力
- ED25519 指令化签名：`instruction=<X>&[k=v...]&timestamp=<ms>&window=<ms>`
- 公共 REST：markets、ticker、depth、trades、klines、markPrices、openInterest、fundingRates、status/ping/time
- 私有 REST：account、capital、collateral、borrowLend positions、order limits、下单/撤单/批量/一键撤、订单查询/列表、持仓、历史（WAPI：订单/成交/资金费/充提/地址）
- WS：公共与私有订阅，支持签名订阅、自动重连与重订阅
- CLI：覆盖常用查询、下单、历史与 WS 订阅

## 打赏
如果此项目对你有帮助，欢迎在此请我喝咖啡：http://buymeacoffee.com/jumbokun

