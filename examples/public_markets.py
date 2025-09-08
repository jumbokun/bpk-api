from backpack_connector import Client


def main():
    c = Client()
    print("Time:", c.market.time())
    markets = c.market.list_markets()
    print("Markets count:", len(markets))
    eth = c.market.get_market("ETH_USDC")
    print("ETH_USDC:", eth)


if __name__ == "__main__":
    main()
