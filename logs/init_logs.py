import csv

with open('logs/trades.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['timestamp', 'ticker', 'action', 'entry_price', 'exit_price', 'quantity', 'pnl', 'account_balance'])
