import sys
import os
import traceback

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd
import yfinance as yf
import logging

from core.data import clean_data
from core.indicators import add_technical_indicators
from core.signals import generate_signals
from core.universe import LIQUID_TICKERS
from config.risk_options import SIMULATED_CAPITAL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def error_hook(type, value, tb):
    print("".join(traceback.format_exception(type, value, tb)))
sys.excepthook = error_hook

def fetch_price_data(ticker, lookback_days=180):
    try:
        df = yf.download(ticker, period=f"{lookback_days}d", interval="1d", progress=False)
        df.reset_index(inplace=True)
        df.columns = [str(col).lower() for col in df.columns]
        print(f"{ticker} columns: {df.columns}")  # Debug
        df = clean_data(df)
        print(f"After flattening: {df.columns}")  # Debug
        return df
    except Exception as e:
        logger.error(f"Failed to fetch data for {ticker}: {e}")
        return pd.DataFrame()

def safe_signal(row, key):
    """Safely get a scalar signal value, defaulting to 0 if missing/invalid."""
    val = row.get(key, 0)
    if isinstance(val, (pd.Series, list)):
        if len(val) == 1:
            val = val[0]
        else:
            print(f"Warning: Row signal {key} is a Series/list of length {len(val)}, defaulting to 0.")
            return 0
    try:
        return int(val)
    except Exception:
        try:
            return float(val)
        except Exception:
            print(f"Warning: Could not convert {key} value '{val}' to number, defaulting to 0.")
            return 0

def simulate_trades(df, starting_balance=10000):
    balance = starting_balance
    position = 0  # +1 = long, -1 = short, 0 = flat
    entry_price = 0
    trades = []

    for _, row in df.iterrows():
        close = row['close']
        buy = safe_signal(row, 'Buy_Signal')
        sell = safe_signal(row, 'Short_Signal')
        date = row['date'] if 'date' in row else None

        if buy and position <= 0:
            if position == -1:
                balance += entry_price - close
                trades.append((date, 'CLOSE SHORT', close, balance))
            position = 1
            entry_price = close
            trades.append((date, 'OPEN LONG', close, balance))
        elif sell and position >= 0:
            if position == 1:
                balance += close - entry_price
                trades.append((date, 'CLOSE LONG', close, balance))
            position = -1
            entry_price = close
            trades.append((date, 'OPEN SHORT', close, balance))
    if position != 0:
        final = df.iloc[-1]['close']
        final_date = df.iloc[-1]['date'] if 'date' in df.iloc[-1] else None
        if position == 1:
            balance += final - entry_price
            trades.append((final_date, 'CLOSE LONG (FINAL)', final, balance))
        elif position == -1:
            balance += entry_price - final
            trades.append((final_date, 'CLOSE SHORT (FINAL)', final, balance))
    return balance, trades

def run_backtests():
    logger.info("🔁 Starting backtests...")
    account_balance = SIMULATED_CAPITAL

    print("LIQUID_TICKERS:", LIQUID_TICKERS)  # Debug

    results = {}
    for ticker in LIQUID_TICKERS:
        logger.info(f"➡️ Backtesting {ticker}...")
        df = fetch_price_data(ticker)
        print(f"{ticker} DataFrame shape: {df.shape}")  # Debug
        if df.empty:
            print(f"{ticker}: DataFrame empty, skipping.")
            continue

        df = add_technical_indicators(df)
        df = generate_signals(df)

        # Ensure required columns exist
        if 'Buy_Signal' not in df.columns or 'Short_Signal' not in df.columns:
            print(f"{ticker}: Missing signal columns after generate_signals(). Skipping.")
            continue

        final_balance, trades = simulate_trades(df, starting_balance=account_balance)
        pnl = final_balance - account_balance
        results[ticker] = {
            'final_PnL': pnl,
            'num_trades': len(trades)
        }
        print(f"\n=== {ticker} ===")
        print(f"Final P/L: ${pnl:.2f}")
        print("Trades:")
        for t in trades:
            print(t)
        print("\n")
        logger.info(f"{ticker} Backtest Result: P/L ${pnl:.2f} | Trades: {len(trades)}")

    results_df = pd.DataFrame([
        {'ticker': t, 'final_PnL': r['final_PnL'], 'num_trades': r['num_trades']}
        for t, r in results.items()
    ])
    results_df.to_csv('backtest/backtest_summary.csv', index=False)
    print("Backtest summary saved to backtest/backtest_summary.csv")

    logger.info("✅ Backtesting complete.")

if __name__ == "__main__":
    run_backtests()
