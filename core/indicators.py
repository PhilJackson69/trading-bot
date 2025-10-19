import pandas as pd
import ta

def add_technical_indicators(df):
    df = df.copy()

    df['RSI'] = ta.momentum.RSIIndicator(close=df['close'], window=14).rsi()
    df['EMA_12'] = ta.trend.EMAIndicator(close=df['close'], window=12).ema_indicator()
    df['EMA_26'] = ta.trend.EMAIndicator(close=df['close'], window=26).ema_indicator()
    df['MACD'] = ta.trend.MACD(close=df['close']).macd()
    df['ATR'] = ta.volatility.AverageTrueRange(
        high=df['high'],
        low=df['low'],
        close=df['close'],
        window=14
    ).average_true_range()

    df['Buy_Signal'] = (
        (df['EMA_12'] > df['EMA_26']) &
        (df['RSI'] > 50) &
        (df['MACD'] > 0)
    )

    df['Short_Signal'] = (
        (df['EMA_12'] < df['EMA_26']) &
        (df['RSI'] < 50) &
        (df['MACD'] < 0)
    )

    df = df.dropna().reset_index(drop=True)
    return df
