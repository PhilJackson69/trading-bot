# core/backtest.py
import pandas as pd
from datetime import timedelta
from typing import Callable

def run_backtest(
    df: pd.DataFrame,
    strategy_func: Callable,
    sl_atr: float = 1.5,
    tp_pct: float = 0.04,
    starting_balance: float = 10000,
    fixed_trade_amount: float = 500
) -> dict:
    """
    Run a backtest on a strategy function using given SL/TP and position sizing.
    """
    df = df.copy()
    df = strategy_func(df)
    trades = []
    in_position = False
    balance = starting_balance
    position = {}

    for i in range(1, len(df)):
        row = df.iloc[i]
        prev_row = df.iloc[i - 1]

        # Check entry
        if not in_position:
            if row.get("Buy_Signal"):
                entry_price = row["Close"]
                sl = entry_price - row["ATR"] * sl_atr
                tp = entry_price + entry_price * tp_pct
                qty = fixed_trade_amount // entry_price
                if qty > 0:
                    position = {
                        "type": "long",
                        "entry_price": entry_price,
                        "sl": sl,
                        "tp": tp,
                        "qty": qty,
                        "entry_date": row["Date"]
                    }
                    in_position = True

            elif row.get("Short_Signal"):
                entry_price = row["Close"]
                sl = entry_price + row["ATR"] * sl_atr
                tp = entry_price - entry_price * tp_pct
                qty = fixed_trade_amount // entry_price
                if qty > 0:
                    position = {
                        "type": "short",
                        "entry_price": entry_price,
                        "sl": sl,
                        "tp": tp,
                        "qty": qty,
                        "entry_date": row["Date"]
                    }
                    in_position = True

        # Check exit
        elif in_position:
            current_price = row["Close"]
            exit = False
            reason = ""

            if position["type"] == "long":
                if current_price <= position["sl"]:
                    exit = True
                    reason = "stop_loss"
                elif current_price >= position["tp"]:
                    exit = True
                    reason = "take_profit"
            else:  # short
                if current_price >= position["sl"]:
                    exit = True
                    reason = "stop_loss"
                elif current_price <= position["tp"]:
                    exit = True
                    reason = "take_profit"

            if exit:
                pnl = (current_price - position["entry_price"]) * position["qty"]
                if position["type"] == "short":
                    pnl *= -1
                trades.append({
                    "Entry Date": position["entry_date"],
                    "Exit Date": row["Date"],
                    "Ticker": row["ticker"] if "ticker" in row else "N/A",
                    "Type": position["type"],
                    "Qty": position["qty"],
                    "Entry Price": position["entry_price"],
                    "Exit Price": current_price,
                    "PnL": pnl,
                    "Reason": reason
                })
                balance += pnl
                in_position = False

    total_pnl = sum(t["PnL"] for t in trades)
    num_trades = len(trades)
    win_trades = [t for t in trades if t["PnL"] > 0]
    win_rate = len(win_trades) / num_trades if num_trades else 0
    avg_return = total_pnl / num_trades if num_trades else 0

    return {
        "summary": {
            "Total Trades": num_trades,
            "Total PnL": round(total_pnl, 2),
            "Final Balance": round(balance, 2),
            "Win Rate": round(win_rate * 100, 2),
            "Avg Return/Trade": round(avg_return, 2),
        },
        "trades": trades
    }
