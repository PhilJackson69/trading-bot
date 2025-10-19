# streamlit_app.py

import streamlit as st
import pandas as pd
from core.data import download_data
from core.backtest import backtest
from core.signals import STRATEGY_FUNCTIONS
from core.trader import fetch_trade_logs
import json

st.set_page_config(page_title="Trading Bot Dashboard", layout="wide")
st.title("📊 Trading Bot Optimization & Live Trades")

TICKERS = ["AAPL", "AMD", "MSFT"]
STRATEGIES = list(STRATEGY_FUNCTIONS.keys())
LOOKBACK_DAYS = 90

@st.cache_data(show_spinner=False)
def optimize_strategies():
    optimized_results = {}

    for ticker in TICKERS:
        df = download_data(ticker, lookback_days=LOOKBACK_DAYS)
        best_return = -float("inf")
        best_strategy = None
        best_sl_atr = 1.0
        best_tp_pct = 0.02

        for strategy in STRATEGIES:
            for sl in [1.0, 1.5]:
                for tp in [0.02, 0.03, 0.04]:
                    result = backtest(df.copy(), sl_atr=sl, tp_pct=tp, strategy_name=strategy)
                    if result["total_return_pct"] > best_return:
                        best_return = result["total_return_pct"]
                        best_strategy = strategy
                        best_sl_atr = sl
                        best_tp_pct = tp

        optimized_results[ticker] = {
            "strategy": best_strategy,
            "sl_atr": best_sl_atr,
            "tp_pct": best_tp_pct
        }

    with open("optimized_params.json", "w") as f:
        json.dump(optimized_results, f)

    return optimized_results

st.header("🔥 Optimized Strategy Parameters")
results = optimize_strategies()

for ticker in TICKERS:
    result = results[ticker]
    st.subheader(f"🧠 {ticker}")
    st.write(f"**Strategy:** {result['strategy']}")
    st.write(f"**SL (ATR):** {result['sl_atr']}")
    st.write(f"**TP (%):** {result['tp_pct'] * 100:.1f}%")
    st.markdown("---")

st.header("📈 Live Trade Logs")

try:
    logs = fetch_trade_logs()
    if logs:
        df_logs = pd.DataFrame(logs)
        st.dataframe(df_logs)
    else:
        st.write("No trade logs found.")
except Exception as e:
    st.error(f"Failed to load trade logs: {e}")
