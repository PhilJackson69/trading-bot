import os
import json
import pandas as pd
from alpaca_trade_api import REST

def execute_trade(api, ticker, latest_row, best_sl_atr, best_tp_pct, account_balance, risk_per_trade, fixed_trade_amount):
    # Dynamically find the close column
    close_col = [col for col in latest_row.index if col.startswith("close_")]
    if not close_col:
        print(f"[SKIP] No close column found for {ticker}")
        return
    entry_price = latest_row[close_col[0]]

    # Validate entry price
    if entry_price <= 0 or pd.isna(entry_price):
        print(f"[SKIP] Invalid entry price for {ticker}")
        return

    # Determine trade direction
    if latest_row.get("Buy_Signal", False):
        side = "buy"
    elif latest_row.get("Short_Signal", False):
        side = "sell"
    else:
        print(f"[⏭️ NO SIGNAL] No trade signal for {ticker}")
        return

    # Calculate quantity
    qty = int(fixed_trade_amount / entry_price)
    if qty == 0:
        print(f"[SKIP] Not enough capital to trade {ticker}")
        return

    # Calculate SL/TP
    sl_price = round(entry_price - best_sl_atr, 2) if side == "buy" else round(entry_price + best_sl_atr, 2)
    tp_price = round(entry_price * (1 + best_tp_pct), 2) if side == "buy" else round(entry_price * (1 - best_tp_pct), 2)

    # Submit the order
    try:
        api.submit_order(
            symbol=ticker,
            qty=qty,
            side=side,
            type="limit",
            time_in_force="gtc",
            limit_price=entry_price,
            order_class="bracket",
            stop_loss={"stop_price": sl_price},
            take_profit={"limit_price": tp_price}
        )
        print(f"[✅ ORDER] {side.upper()} {qty} {ticker} @ {entry_price}, SL: {sl_price}, TP: {tp_price}")
    except Exception as e:
        print(f"[❌ ERROR] Failed to execute trade for {ticker}: {e}")
