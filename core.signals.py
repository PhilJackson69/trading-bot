import pandas as pd
from core.utils import calculate_rsi

# --- Strategy 1: EMA Crossover ---
def ema_strategy(df):
    df['EMA_12'] = df['close'].ewm(span=12, adjust=False).mean()
    df['EMA_26'] = df['close'].ewm(span=26, adjust=False).mean()
    df['Buy_Signal'] = (df['EMA_12'] > df['EMA_26']) & (df['EMA_12'].shift(1) <= df['EMA_26'].shift(1))
    df['Short_Signal'] = (df['EMA_12'] < df['EMA_26']) & (df['EMA_12'].shift(1) >= df['EMA_26'].shift(1))
    return df

# --- Strategy 2: MACD + RSI ---
def macd_rsi_strategy(df):
    df['EMA_12'] = df['close'].ewm(span=12, adjust=False).mean()
    df['EMA_26'] = df['close'].ewm(span=26, adjust=False).mean()
    df['MACD'] = df['EMA_12'] - df['EMA_26']
    df['RSI'] = calculate_rsi(df['close'])
    df['Buy_Signal'] = (df['MACD'] > 0) & (df['RSI'] < 30)
    df['Short_Signal'] = (df['MACD'] < 0) & (df['RSI'] > 70)
    return df

# --- Strategy Selector ---
def select_best_strategy(df):
    results = {}
    for name, strategy_func in STRATEGY_FUNCTIONS.items():
        try:
            test_df = strategy_func(df.copy())
            trades = test_df['Buy_Signal'].sum() + test_df['Short_Signal'].sum()
            results[name] = trades
        except Exception as e:
            print(f"[ERROR] Strategy {name} failed: {e}")
            results[name] = 0

    best = max(results, key=results.get)
    return best

# --- Strategy Registry ---
STRATEGY_FUNCTIONS = {
    'ema_strategy': ema_strategy,
    'macd_rsi_strategy': macd_rsi_strategy
}
