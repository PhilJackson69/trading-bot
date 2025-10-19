from config.risk_options import api
from core.options_trader import evaluate_and_trade_options

evaluate_and_trade_options(api, "TSLA", "buy")  # Try a bullish call
