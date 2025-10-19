import os
import logging
from alpaca_trade_api.rest import REST, TimeFrame, URL
from dotenv import load_dotenv

load_dotenv()

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load credentials
KEY_ID = os.getenv("APCA_API_KEY_ID")
SECRET_KEY = os.getenv("APCA_API_SECRET_KEY")
BASE_URL = os.getenv("APCA_API_BASE_URL", "https://paper-api.alpaca.markets")

if not KEY_ID or not SECRET_KEY:
    raise EnvironmentError("Missing Alpaca API credentials.")

# Alpaca REST clients
api = REST(KEY_ID, SECRET_KEY, base_url=URL(BASE_URL))

# Optional: separate options client if needed (same credentials)
# OPTIONS_BASE_URL = BASE_URL.replace("paper-api", "paper-api-options")
# options_api = REST(KEY_ID, SECRET_KEY, base_url=URL(OPTIONS_BASE_URL))

# Constants
RISK_PER_TRADE = 0.04  # 4% risk allocation per trade
FIXED_TRADE_AMOUNT = 200  # Minimum capital per trade in dollars
CAPITAL_THRESHOLD = 1000  # If capital is below this, always use FIXED_TRADE_AMOUNT

# Option trading enabled flag
ENABLE_OPTIONS_TRADING = True
