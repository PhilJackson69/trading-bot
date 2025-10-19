# backtest/runner.py

import os
import pandas as pd
import yfinance as yf
from core.data import clean_data
from core.indicators import add_technical_indicators
from core.signals import generate_signals
from core.universe import LIQUID_TICKERS

def run_backtest(ticker):
    print(f"\n🔍 Backtesting {ticker}...")

    try:
        df = yf.download(ticker, period="6mo", interval="1d", progress=False)

        # Flatten multi-index columns (from yf auto_adjust change)
        if isinstance(df.columns[0], tuple):
            df.columns = ['_'.join([str(c) for c in col]).lower() for col in df.columns]
        else:
            df.columns = [col.lower() for col in df.columns]

        # Rename specific columns to generic names
        rename_map = {
            f"close_{ticker.lower()}": "close",
            f"open_{ticker.lower()}": "open",
            f"high_{ticker.lower()}": "high",
            f"low_{ticker.lower()}": "low",
            f"volume_{ticker.lower()}": "volume",
            f"adj close_{ticker.lower()}": "adj_close",  # if needed
            "date": "date"
        }
        df.rename(columns=rename_map, inplace=True)

        df.reset_index(inplace=True)
        df = clean_data(df)
        df = add_technical_indicators(df)
        df = generate_signals(df)

        buy_signals = df['Buy_Signal'].sum() if 'Buy_Signal' in df else 0
        short_signals = df['Short_Signal'].sum() if 'Short_Signal' in df else 0

        print(f"Buy signals: {buy_signals}, Short signals: {short_signals}")
        return df[df['Buy_Signal'] | df['Short_Signal']]

    except Exception as e:
        print(f"[ERROR] Backtest failed for {ticker}: {e}")
        return pd.DataFrame()

def main():
    print("📊 Running backtests...")

    for ticker in LIQUID_TICKERS:
        run_backtest(ticker)

if __name__ == "__main__":
    main()

