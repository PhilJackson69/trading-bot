import pandas as pd

def evaluate_performance(df, account_balance):
    buy_col = "Buy_Signal"
    sell_col = "Short_Signal"

    print("EVAL COLS:", list(df.columns))
    print("buy_col:", buy_col, "sell_col:", sell_col)

    buy_col_actual = df[buy_col] if buy_col in df.columns else df.filter(like=buy_col)
    sell_col_actual = df[sell_col] if sell_col in df.columns else df.filter(like=sell_col)

    if isinstance(buy_col_actual, pd.DataFrame):
        buy_col_actual = buy_col_actual.iloc[:, 0]
    if isinstance(sell_col_actual, pd.DataFrame):
        sell_col_actual = sell_col_actual.iloc[:, 0]

    buy_signals = pd.to_numeric(buy_col_actual, errors="coerce").fillna(0).astype(int).sum()
    sell_signals = pd.to_numeric(sell_col_actual, errors="coerce").fillna(0).astype(int).sum()
    num_trades = buy_signals + sell_signals

    return {
        "total_trades": int(num_trades),
        "buy_signals": int(buy_signals),
        "sell_signals": int(sell_signals),
        # "final_balance": ... # whatever else you want here
    }
