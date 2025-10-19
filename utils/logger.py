import os
import csv
from datetime import datetime

LOG_DIR = "logs"
SIGNAL_LOG = os.path.join(LOG_DIR, "signals.csv")
TRADE_LOG = os.path.join(LOG_DIR, "trades.csv")

os.makedirs(LOG_DIR, exist_ok=True)

def log_signal(ticker, date, close, buy, short, strategy):
    with open(SIGNAL_LOG, mode='a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([ticker, date, close, buy, short, strategy])

def log_trade(ticker, action, price, sl, tp, size):
    with open(TRADE_LOG, mode='a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([datetime.utcnow(), ticker, action, price, sl, tp, size])
