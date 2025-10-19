import pandas as pd

def detect_short_squeeze(df, short_interest_col='short_interest', volume_col='volume', avg_volume_col='avg_volume',
                         volume_spike_factor=1.0,  # lowered threshold for testing
                         short_interest_threshold=0.1):  # lowered threshold for testing
    """
    Adds a 'Short_Squeeze_Signal' column to df indicating potential short squeeze conditions.
    """
    df = df.copy()  # Work on a copy to avoid SettingWithCopyWarning
    df['Volume_Spike'] = df[volume_col] >= (df[avg_volume_col] * volume_spike_factor)
    df['High_Short_Interest'] = df[short_interest_col] >= short_interest_threshold
    df['Short_Squeeze_Signal'] = df['Volume_Spike'] & df['High_Short_Interest']

    print("[DEBUG] Short squeeze signals:\n", df[['ticker', 'date', 'Short_Squeeze_Signal']].tail())
    return df

def filter_squeeze_candidates(tickers_df, short_interest_data, volume_data, avg_volume_days=20):
    """
    Returns a list of tickers from tickers_df that currently show short squeeze signals.
    """
    candidates = []
    for ticker in tickers_df['ticker']:
        si = short_interest_data[short_interest_data['ticker'] == ticker]
        vol = volume_data[volume_data['ticker'] == ticker].copy()  # copy to avoid SettingWithCopyWarning

        if si.empty or vol.empty:
            print(f"[WARN] Missing data for ticker {ticker}, skipping.")
            continue

        vol.loc[:, 'avg_volume'] = vol['volume'].rolling(window=avg_volume_days, min_periods=1).mean()

        merged = pd.merge(si, vol, on=['ticker', 'date'])
        merged = detect_short_squeeze(merged)

        if not merged.empty and merged['Short_Squeeze_Signal'].iloc[-1]:
            candidates.append(ticker)

    print(f"[DEBUG] Squeeze candidates detected: {candidates}")
    return candidates
