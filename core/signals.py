import pandas as pd

def generate_signals(df):
    """
    Adds Buy_Signal and Short_Signal columns to df using simple strategies.
    Buy_Signal and Short_Signal will be 0 or 1 per row (never lists/Series!).
    """
    # Example: simple EMA crossover for Buy/Sell
    # (Use your real strategy here)
    df['EMA12'] = df['close'].ewm(span=12, adjust=False).mean()
    df['EMA26'] = df['close'].ewm(span=26, adjust=False).mean()

    # Buy when EMA12 crosses above EMA26, Sell/Short when EMA12 crosses below EMA26
    df['Buy_Signal'] = ((df['EMA12'] > df['EMA26']) & (df['EMA12'].shift(1) <= df['EMA26'].shift(1))).astype(int)
    df['Short_Signal'] = ((df['EMA12'] < df['EMA26']) & (df['EMA12'].shift(1) >= df['EMA26'].shift(1))).astype(int)

    # Remove any NaNs just in case (first few rows)
    df[['Buy_Signal', 'Short_Signal']] = df[['Buy_Signal', 'Short_Signal']].fillna(0).astype(int)

    return df

# If you want to test this as a script, add below (optional, safe to leave out):
if __name__ == "__main__":
    # Quick test with fake data
    data = {
        'close': [10, 11, 12, 11, 12, 14, 13, 12, 15, 16, 14, 17]
    }
    test_df = pd.DataFrame(data)
    result = generate_signals(test_df)
    print(result)
