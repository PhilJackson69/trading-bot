import pandas as pd

def analyze_trades(csv_file="iteration_18_trades.csv"):
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"[ERROR] No trade log found at {csv_file}")
        return

    total_trades = len(df)
    wins = df[df["return_pct"] > 0]
    losses = df[df["return_pct"] <= 0]

    win_rate = len(wins) / total_trades * 100 if total_trades > 0 else 0
    avg_return = df["return_pct"].mean()
    total_pnl = df["pnl"].sum()
    avg_holding = df["holding_days"].mean()

    print("\n📊 Performance Summary:")
    print("-" * 35)
    print(f"Total Trades     : {total_trades}")
    print(f"Win Rate         : {win_rate:.2f}%")
    print(f"Avg Return       : {avg_return:.2f}%")
    print(f"Total P&L        : ${total_pnl:.2f}")
    print(f"Avg Holding Days : {avg_holding:.1f}")
    print("-" * 35)

    print("\n🏆 Top 5 Trades by Return:")
    print(df.sort_values(by="return_pct", ascending=False).head(5)[["ticker", "side", "return_pct", "pnl"]].to_string(index=False))

    print("\n💩 Worst 5 Trades by Return:")
    print(df.sort_values(by="return_pct").head(5)[["ticker", "side", "return_pct", "pnl"]].to_string(index=False))


if __name__ == "__main__":
    analyze_trades()
