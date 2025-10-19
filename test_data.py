import os
from dotenv import load_dotenv
import alpaca_trade_api as tradeapi

load_dotenv()

api = tradeapi.REST(
    os.getenv("ALPACA_API_KEY"),
    os.getenv("ALPACA_SECRET_KEY"),
    os.getenv("ALPACA_BASE_URL"),
    api_version='v2'
)

try:
    bars = api.get_bars("AAPL", timeframe="1Day", limit=5).df
    if bars.empty:
        print("⚠️ Still no data returned.")
    else:
        print("✅ Data returned:")
        print(bars.head())
except Exception as e:
    print("❌ Error fetching data:", e)
