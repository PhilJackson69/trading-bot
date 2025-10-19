import csv
import os
from datetime import datetime

LOG_FILE = "trades_log.csv"

def log_trade(ticker, signal_type, qty, entry_price, tp_price, sl_price):
    file_exists = os.path.isfile(LOG_FILE)

    with open(LOG_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow([
                "timestamp", "ticker", "signal_type", "qty", "entry_price", "take_profit", "stop_loss"
            ])
        
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ticker,
            signal_type,
            qty,
            round(entry_price, 2),
            round(tp_price, 2),
            round(sl_price, 2)
        ])
