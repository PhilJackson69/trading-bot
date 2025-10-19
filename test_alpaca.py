import os
from dotenv import load_dotenv
import alpaca_trade_api as tradeapi

load_dotenv()  # Load keys from .env

api = tradeapi.REST(
    os.getenv("ALPACA_API_KEY"),
    os.getenv("ALPACA_SECRET_KEY"),
    os.getenv("ALPACA_BASE_URL"),
)

account = api.get_account()
print("✅ Connected to Alpaca!")
print("Account equity:", account.equity)
