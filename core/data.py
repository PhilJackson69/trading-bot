import yfinance as yf
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def download_data(ticker: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    try:
        raw_data = yf.download(tickers=ticker, period=period, interval=interval, progress=False)
        raw_data.reset_index(inplace=True)
        raw_data.columns = [col.lower() for col in raw_data.columns]
        return clean_data(raw_data)
    except Exception as e:
        logger.error(f"[ERROR] Failed to download data for {ticker}: {e}")
        return pd.DataFrame()

def clean_data(df):
    """
    Flattens MultiIndex columns from yfinance multi-ticker download,
    so you always get 'date', 'open', 'high', 'low', 'close', 'volume'.
    """
    # If MultiIndex, flatten to first level (drop ticker)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [col[0].lower() for col in df.columns]
    else:
        # For columns that are actually strings like "('close', 'aapl')"
        flat_cols = []
        for col in df.columns:
            if isinstance(col, tuple):
                flat_cols.append(col[0].lower())
            elif isinstance(col, str) and col.startswith("("):
                # Try to eval the string and extract first element if tuple-like string
                try:
                    t = eval(col)
                    if isinstance(t, tuple):
                        flat_cols.append(t[0].lower())
                    else:
                        flat_cols.append(col.lower())
                except:
                    flat_cols.append(col.lower())
            else:
                flat_cols.append(col.lower())
        df.columns = flat_cols

    print("After flattening:", df.columns)

    # Only keep columns if they exist in the DataFrame
    keep_cols = ['date', 'open', 'high', 'low', 'close', 'volume']
    existing_cols = [col for col in keep_cols if col in df.columns]
    df = df[existing_cols]
    return df
