# --- Backtest Configuration Settings ---

# Use reduced capital mode (e.g., paper trading style backtests)
USE_REDUCED_CAPITAL = True
SIMULATED_CAPITAL = 750.0  # Starting paper money

# SL/TP optimization ranges
SL_ATR_VALUES = [1.0, 1.25, 1.5, 1.75, 2.0]
TP_PCT_VALUES = [0.03, 0.04, 0.05, 0.06]

# Risk Settings
RISK_PER_TRADE = 0.04
FIXED_TRADE_AMOUNT = 100.0
CAPITAL_THRESHOLD = 200.0

# Strategy to test (from signals module)
TEST_STRATEGY = "ema_strategy"  # Replace with "macd_rsi_strategy", etc.

# Lookback range in days for historical backtest
LOOKBACK_DAYS = 90

# Enable CSV logging of backtest results
LOG_RESULTS = True
