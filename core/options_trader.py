import datetime
import csv
import os
import requests
import pandas as pd
yf_earnings_cache = {}

def load_short_interest_data(path='data/short_interest.csv'):
    try:
        df = pd.read_csv(path)
        df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
        return df
    except Exception as e:
        print(f"[ERROR] Failed to load short interest data: {e}")
        return pd.DataFrame()

def get_high_short_interest_tickers(df, min_short_float=20.0, min_utilization=90.0, min_days_to_cover=2.0):
    try:
        filtered = df[
            (df['short_float'] >= min_short_float) &
            (df['utilization'] >= min_utilization) &
            (df['days_to_cover'] >= min_days_to_cover)
        ]
        return filtered['ticker'].tolist()
    except KeyError as e:
        print(f"[ERROR] Missing expected column in short interest data: {e}")
        return []

def is_earnings_within_week(ticker):
    from yfinance import Ticker

    if ticker in yf_earnings_cache:
        earnings_date = yf_earnings_cache[ticker]
    else:
        try:
            cal = Ticker(ticker).calendar
            if cal is not None and not cal.empty:
                earnings_date = pd.to_datetime(cal.loc['Earnings Date'][0])
                yf_earnings_cache[ticker] = earnings_date
            else:
                return False
        except Exception as e:
            print(f"[EARNINGS ERROR] Could not retrieve for {ticker}: {e}")
            return False

    return 0 <= (earnings_date - pd.Timestamp.today()).days <= 7

# --- Options logic ---
from config.risk_options import max_contract_cost, max_bid_ask_spread, min_open_interest

TRADE_LOG_PATH = "logs/options_trades.csv"
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")  # Store this in your .env file

# Ensure log directory exists
os.makedirs(os.path.dirname(TRADE_LOG_PATH), exist_ok=True)

def log_option_trade(ticker, option, quantity, entry_price, take_profit_price, stop_loss_price):
    with open(TRADE_LOG_PATH, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([
            datetime.datetime.now().isoformat(),
            ticker,
            option.symbol,
            option.type,
            option.strike_price,
            option.expiration_date,
            quantity,
            entry_price,
            take_profit_price,
            stop_loss_price
        ])

def send_slack_alert(message):
    if SLACK_WEBHOOK_URL:
        try:
            requests.post(SLACK_WEBHOOK_URL, json={"text": message})
        except Exception as e:
            print(f"[SLACK ERROR] {e}")

def get_next_friday():
    today = datetime.date.today()
    days_ahead = 4 - today.weekday()  # Friday = 4
    if days_ahead <= 0:
        days_ahead += 7
    return today + datetime.timedelta(days=days_ahead)

def find_liquid_atm_option(api, ticker, direction):
    expiry = get_next_friday().strftime('%Y-%m-%d')
    options = api.get_options_chain(ticker, expiry=expiry)

    if not options:
        return None

    underlying_price = api.get_latest_trade(ticker).price
    strikes = sorted(set(float(o.strike_price) for o in options))
    best_strike = min(strikes, key=lambda s: abs(s - underlying_price))

    filtered = [
        o for o in options
        if float(o.strike_price) == best_strike
        and o.type == ('call' if direction == 'buy' else 'put')
        and o.expiration_date == expiry
        and o.ask_price > 0
        and o.bid_price > 0
        and (o.ask_price - o.bid_price) / o.ask_price <= max_bid_ask_spread
        and o.open_interest >= min_open_interest
    ]

    return filtered[0] if filtered else None

def evaluate_and_trade_options(api, ticker, direction):
    option = find_liquid_atm_option(api, ticker, direction)

    if not option:
        print(f"[OPTIONS] ❌ No liquid {direction.upper()} option for {ticker}")
        return

    entry_price = option.ask_price
    quantity = max(1, int(max_contract_cost // (entry_price * 100)))

    take_profit_price = round(entry_price * 1.5, 2)   # +50%
    stop_loss_price = round(entry_price * 0.7, 2)     # -30%

    try:
        api.submit_order(
            symbol=option.symbol,
            qty=quantity,
            side='buy',
            type='market',
            time_in_force='gfd',
            order_class='bracket',
            take_profit={'limit_price': take_profit_price},
            stop_loss={'stop_price': stop_loss_price}
        )

        log_option_trade(ticker, option, quantity, entry_price, take_profit_price, stop_loss_price)

        message = (
            f"📈 *TRADE EXECUTED*\n"
            f"Ticker: {ticker}\n"
            f"Type: {option.type.upper()} | Strike: {option.strike_price} | Exp: {option.expiration_date}\n"
            f"Qty: {quantity} | Entry: ${entry_price}\n"
            f"TP: ${take_profit_price} | SL: ${stop_loss_price}"
        )
        send_slack_alert(message)

        print(f"[OPTIONS] ✅ {ticker} {option.type.upper()} {option.strike_price} x{quantity} @ {entry_price} TP: {take_profit_price}, SL: {stop_loss_price}")

    except Exception as e:
        print(f"[OPTIONS ERROR] {e}")
