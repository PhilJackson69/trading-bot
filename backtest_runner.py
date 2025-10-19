import sys
import os
import traceback

# Add the project root to the sys.path for absolute imports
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

# Error hook for full tracebacks on crash
def error_hook(type, value, tb):
    print("".join(traceback.format_exception(type, value, tb)))
sys.excepthook = error_hook

# -- Load Data For Backtest --
def fetch_price_data(ticker, lookback_days=180):
    try:
        df = yf.download(ticker, period=f"{lookback_days}d", interval="1d", progress=False)
        df.reset_index(inplace=True)
        df.columns = [str(col).lower() for col in df.columns]
        print(f"{ticker} columns: {df.columns}")  # Debug
        return clean_data(df)
    except Exception as e:
        logger.error(f"Failed to fetch data for {ticker}: {e}")
        return pd.DataFrame()

# -- Trade Simulation --
def simulate_trades(df, starting_balance=10000):
    balance = starting_balance
    position = 0  # +1 = long, -1 = short, 0 = flat
    entry_price = 0
    trades = []

    for _, row in df.iterrows():
        close = row['close']
        buy = row.get('Buy_Signal', 0)
        sell = row.get('Short_Signal', 0)
        date = row.get('date', None)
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
        final_date = df.iloc[-1].get('date', None)
        if position == 1:
            balance += final - entry_price
            trades.append((final_date, 'CLOSE LONG (FINAL)', final, balance))
        elif position == -1:
            balance += entry_price - final
            trades.append((final_date, 'CLOSE SHORT (FINAL)', final, balance))
    return balance, trades

# -- Backtest Runner --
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

    # Optional: Save summary results
    results_df = pd.DataFrame([
        {'ticker': t, 'final_PnL': r['final_PnL'], 'num_trades': r['num_trades']}
        for t, r in results.items()
    ])
    results_df.to_csv('backtest/backtest_summary.csv', index=False)
    print("Backtest summary saved to backtest/backtest_summary.csv")

    logger.info("✅ Backtesting complete.")

# -- Main block --
if __name__ == "__main__":
    run_backtests()
