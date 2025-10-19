from alpaca_trade_api import REST
import os

# Load credentials from environment variables
api_key = os.getenv("APCA_API_KEY_ID")
api_secret = os.getenv("APCA_API_SECRET_KEY")
base_url = os.getenv("APCA_API_BASE_URL", "https://paper-api.alpaca.markets")

# Instantiate Alpaca API client
api = REST(api_key, api_secret, base_url, api_version="v2")

try:
    # Test 1: Check account status
    account = api.get_account()
    print(f"[✅] Connected to Alpaca. Account status: {account.status}")

    # Test 2: Attempt to place a small test order (then cancel it)
    test_order = api.submit_order(
        symbol="AAPL",
        qty=1,
        side="buy",
        type="market",
        time_in_force="day"
    )
    print(f"[✅] Test order submitted: {test_order.id}")

    # Cleanup: cancel test order
    api.cancel_order(test_order.id)
    print("[🧹] Test order cancelled successfully.")

except Exception as e:
    print(f"[❌] Alpaca test failed: {e}")
