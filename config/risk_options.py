import os
import logging
from alpaca_trade_api.rest import REST
from dotenv import load_dotenv

load_dotenv()

# --- Logging Setup ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Load Credentials ---
KEY_ID = os.getenv("APCA_API_KEY_ID")
SECRET_KEY = os.getenv("APCA_API_SECRET_KEY")
BASE_URL = os.getenv("APCA_API_BASE_URL", "https://paper-api.alpaca.markets")

if not KEY_ID or not SECRET_KEY:
    raise EnvironmentError("Missing Alpaca API credentials.")

# --- Options Trading Support ---
# Toggle this to True to enable options logic in the bot
ENABLE_OPTIONS_TRADING = True

# --- Capital and Risk Configuration ---
RISK_PER_TRADE = 0.04           # Risk 4% of available capital per trade
FIXED_TRADE_AMOUNT = 200        # Fallback fixed trade amount if capital is too low
CAPITAL_THRESHOLD = 1000        # If below this, use FIXED_TRADE_AMOUNT

# Simulated account mode — use this for reduced capital testing
USE_REDUCED_CAPITAL = True
SIMULATED_CAPITAL = 750.0       # Starting simulated capital (paper money)

# --- Options Strategy Defaults ---
OPTIONS_STRATEGY = "long_call"  # Supported: "long_call", "long_put" (expandable)
MAX_OPTION_PREMIUM = 150        # Max premium willing to pay per contract
MIN_DTE = 7                     # Minimum days to expiration
MAX_DTE = 30                    # Maximum days to expiration
STRIKE_DISTANCE_PCT = 0.05      # Strike offset from current price (e.g., 5%)
NUM_CONTRACTS = 1               # Number of contracts per trade (can be dynamic)

# --- Notes ---
# You must enable options permissions on Alpaca paper/live trading account.
# Options API is integrated into the same REST client. Example endpoints:
# - api.get('/v2/options/contracts')
# - api.get('/v2/options/orders')
#
# For full docs: https://alpaca.markets/docs/api-references/options/

api = REST(KEY_ID, SECRET_KEY, BASE_URL)

# --- Additional Filters for Options Contracts ---
max_contract_cost = 500           # Max total cost per contract ($)
max_bid_ask_spread = 0.25         # Max acceptable bid-ask spread ($)
min_open_interest = 100           # Minimum open interest required
