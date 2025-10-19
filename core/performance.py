# core/performance.py

import sqlite3
import pandas as pd
from datetime import datetime

def fetch_trade_history(db_path='trades.db'):
    conn = sqlite3.connect(db_path)
    query = "SELECT * FROM trades"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def calculate_performance(df):
    if df.empty:
        return {
            'total_trades': 0,
            'win_rate': 0.0,
            'total_profit': 0.0,
            'avg_return': 0.0
        }

    df['direction'] = df['direction'].str.lower()
    df.sort_values(by='timestamp', inplace=True)
    df['return'] = 0.0

    profit = 0.0
    wins = 0
    count = 0

    for i in range(1, len(df)):
        if df.iloc[i - 1]['direction'] == 'buy' and df.iloc[i]['direction'] == 'sell':
            buy_price = df.iloc[i - 1]['price']
            sell_price = df.iloc[i]['price']
            trade_return = (sell_price - buy_price) / buy_price
            df.at[i, 'return'] = trade_return
            profit += trade_return
            count += 1
            if trade_return > 0:
                wins += 1

    avg_return = profit / count if count else 0.0
    win_rate = (wins / count) * 100 if count else 0.0

    return {
        'total_trades': count,
        'win_rate': round(win_rate, 2),
        'total_profit': round(profit, 4),
        'avg_return': round(avg_return, 4)
    }
