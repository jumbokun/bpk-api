import os
from backpack_connector import Client


def main():
    api_key_b64 = os.getenv("BACKPACK_API_KEY")
    secret_b64 = os.getenv("BACKPACK_API_SECRET")
    if not api_key_b64 or not secret_b64:
        raise SystemExit("Set BACKPACK_API_KEY and BACKPACK_API_SECRET env vars (base64 keys)")
    c = Client(api_key_b64, secret_b64)
    print("Account:", c.account.account())
    print("Capital:", c.account.capital())
    print("Collateral:", c.account.collateral())


if __name__ == "__main__":
    main()
