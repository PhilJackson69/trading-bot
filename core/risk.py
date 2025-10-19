import pandas as pd

def calculate_atr(df, period=14):
    """Calculate Average True Range (ATR) for volatility/risk measure."""
    high_low = df['High'] - df['Low']
    high_close = (df['High'] - df['Close'].shift()).abs()
    low_close = (df['Low'] - df['Close'].shift()).abs()
    ranges = pd.concat([high_low, high_close, low_close], axis=1)
    true_range = ranges.max(axis=1)
    atr = true_range.rolling(window=period, min_periods=1).mean()
    return atr

def calculate_position_size(df, account_balance=10000, risk_per_trade=0.01):
    """
    Calculate position size based on ATR volatility and fixed risk per trade.
    - account_balance: Total available capital
    - risk_per_trade: Fraction of account to risk per trade (e.g., 0.01 = 1%)
    Returns number of shares to buy.
    """
    atr = calculate_atr(df).iloc[-1]
    if pd.isna(atr) or atr == 0:
        return 0
    latest_close = df['Close'].iloc[-1]
    
    # Risk amount in dollars
    risk_amount = account_balance * risk_per_trade
    
    # Stop loss distance = ATR (could multiply by factor, e.g., 1.5)
    stop_loss_distance = atr * 1.5
    
    # Shares = Risk Amount / Stop Loss Distance
    shares = int(risk_amount / stop_loss_distance)
    
    # Cap shares to what can be afforded
    max_shares = int(account_balance / latest_close)
    shares = min(shares, max_shares)
    
    return shares

def apply_trailing_stop(df, entry_price, trailing_atr_multiple=1.5):
    """
    Calculate trailing stop price using ATR.
    - entry_price: price at entry
    - trailing_atr_multiple: multiple of ATR for stop distance
    Returns stop price.
    """
    atr = calculate_atr(df).iloc[-1]
    if pd.isna(atr):
        return None
    stop_price = entry_price - (atr * trailing_atr_multiple)
    return stop_price
