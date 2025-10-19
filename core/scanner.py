import yfinance as yf
import pandas as pd

def scan_tickers(tickers):
    selected = []
    for ticker in tickers:
        df = yf.download(ticker, period="20d", interval="1d", progress=False)
        if len(df) < 10:
            continue  # Skip if not enough data

        df['EMA10'] = df['Close'].ewm(span=10).mean()
        last_close = df['Close'].iloc[-1].item() if hasattr(df['Close'].iloc[-1], 'item') else float(df['Close'].iloc[-1])
        last_ema = df['EMA10'].iloc[-1].item() if hasattr(df['EMA10'].iloc[-1], 'item') else float(df['EMA10'].iloc[-1])
        prev_week_high = df['High'][-5:].max().item() if hasattr(df['High'][-5:].max(), 'item') else float(df['High'][-5:].max())

        hist_vol = df['Close'].pct_change().rolling(5).std().iloc[-1].item() if hasattr(df['Close'].pct_change().rolling(5).std().iloc[-1], 'item') else float(df['Close'].pct_change().rolling(5).std().iloc[-1])
        avg_vol = df['Close'].pct_change().rolling(20).std().mean().item() if hasattr(df['Close'].pct_change().rolling(20).std().mean(), 'item') else float(df['Close'].pct_change().rolling(20).std().mean())

        recent_vol = df['Volume'][-5:].max().item() if hasattr(df['Volume'][-5:].max(), 'item') else float(df['Volume'][-5:].max())
        avg_volume = df['Volume'].mean().item() if hasattr(df['Volume'].mean(), 'item') else float(df['Volume'].mean())

        close_below = (df['Close'][-5:] < last_ema).sum().item() if hasattr((df['Close'][-5:] < last_ema).sum(), 'item') else int((df['Close'][-5:] < last_ema).sum())
        pseudo_si = (close_below > 2) and (recent_vol > 1.5 * avg_volume)

        if (
            (last_close > last_ema and last_close > prev_week_high and hist_vol > 1.2 * avg_vol and recent_vol > 1.5 * avg_volume)
            or pseudo_si
        ):
            selected.append(ticker)

    return selected
