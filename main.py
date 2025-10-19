import logging
import datetime
import threading
import time
import yfinance as yf
import requests
import os
import getpass

# === CONFIGURATION === #
TICKERS = [
    "AMD", "TSLA", "MARA", "COIN", "PLTR",
    "UBER", "SHOP", "ENPH", "CELH", "SMCI",
    "SOFI", "FUBO", "RIVN", "LCID", "AFRM",
    "RIOT", "PYPL", "BABA", "DKNG", "XPEV"
]
TRADING_CAPITAL         = 750
RISK_PER_TRADE          = 0.10       # 10% of capital per spread
SPREAD_WIDTH            = 5.0        # strike difference
NET_DEBIT               = 0.50       # premium per contract
EXPIRY_TARGET_DAYS      = 5          # days until expiration target
MIN_SI_THRESHOLD        = 5.0        # minimum short interest boost to trade
OVERRIDE_SI_TICKERS     = []         # symbols always allowed regardless of SI
TRAILING_STOP_THRESHOLD = 0.35       # 35% drop triggers trailing stop
TAKE_PROFIT_MULTIPLIER  = 2.0        # exit at 2x risk
SLACK_WEBHOOK_URL       = os.getenv("SLACK_WEBHOOK_URL")

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# --- Authentication ---
def login():
    email = input("Email: ")
    password = getpass.getpass("Password: ")
    resp = requests.post(
        "https://api.tastytrade.com/sessions",
        json={"login": email, "password": password}
    )
    resp.raise_for_status()
    token = resp.json()["data"]["session-token"]
    session = requests.Session()
    session.headers.update({
        "Authorization": token,
        "Accept":        "application/json",
        "User-Agent":    "aggressive-bot/1.2",
    })
    logger.info("✅ Login successful.")
    return session

# --- Data & Signals ---
def load_short_interest_boost():
    si_map = {}
    for t in TICKERS:
        try:
            info = yf.Ticker(t).info
            percent = info.get("shortPercentOfFloat", 0.0)
            si_map[t] = percent * (100 if percent <= 1 else 1)
        except Exception:
            si_map[t] = 0.0
    return si_map

def download_data(ticker: str):
    df = yf.Ticker(ticker).history(period="90d", interval="1d", auto_adjust=False)
    df.reset_index(inplace=True)
    df.columns = [c.lower().replace(' ', '_') for c in df.columns]
    if 'close' not in df.columns:
        raise KeyError(f"download_data: missing close in {df.columns}")
    return df

def generate_signals(df):
    df['ema12'] = df['close'].ewm(span=12, adjust=False).mean()
    df['ema26'] = df['close'].ewm(span=26, adjust=False).mean()
    df['buy_signal'] = df['ema12'] > df['ema26']
    df['short_signal'] = df['ema12'] < df['ema26']
    return df

# --- Option Chain Helpers ---
def get_nearest_expiry(session, underlying):
    try:
        resp = session.get(f"https://api.tastytrade.com/option-chains/{underlying}/nested")
        resp.raise_for_status()
        data = resp.json().get("data", {}).get("items", [])
        exps = data[0].get("expirations", []) if data else []
        if not exps:
            return None
        target_date = datetime.date.today() + datetime.timedelta(days=EXPIRY_TARGET_DAYS)
        dates = sorted(datetime.date.fromisoformat(e["expiration-date"]) for e in exps)
        for dt in dates:
            if dt >= target_date:
                return dt.isoformat()
        return dates[-1].isoformat()
    except Exception:
        return None

def find_option_symbol(session, underlying, expiry, strike, right):
    if not expiry:
        return None
    yymmdd = expiry.replace('-', '')[2:]
    try:
        url = f"https://api.tastytrade.com/option-chains/{underlying}/nested?expiration-date={expiry}"
        resp = session.get(url)
        resp.raise_for_status()
        items = resp.json().get("data", {}).get("items", [])
        if not items:
            raise ValueError("empty chain data")
        closest = min(items, key=lambda x: abs(x.get("strike-price", 0) - strike))
        leg_info = closest.get("call") if right == 'C' else closest.get("put")
        symbol = leg_info.get("symbol") if isinstance(leg_info, dict) else None
        if symbol:
            return symbol
        s = int(round(strike * 1000))
        strike_str = f"{s:08d}"
        suffix = 'C' if right == 'C' else 'P'
        return f"{underlying}{yymmdd}{suffix}{strike_str}"
    except Exception as e:
        logger.error(f"[{underlying}] find_option_symbol error: {e}")
        return None

# --- Order Placement ---
def place_spread(session, account, long_sym, short_sym, debit, qty=1):
    payload = {
        "order-type": "LIMIT",
        "time-in-force": "GTC",
        "session": "NORMAL",
        "complex-order-strategy-type": "VERTICAL",
        "price": debit,
        "price-effect": "DEBIT",
        "legs": [
            {"symbol": long_sym,  "instruction": "BUY_TO_OPEN",  "quantity": qty},
            {"symbol": short_sym, "instruction": "SELL_TO_OPEN", "quantity": qty}
        ]
    }
    url = f"https://api.tastytrade.com/accounts/{account}/orders"
    logger.debug(f"Order payload: {payload}")
    resp = session.post(url, json=payload)
    logger.debug(f"Order response status: {resp.status_code}, body: {resp.text}")
    resp.raise_for_status()
    return resp.json()

# --- Position Management Stub ---
def track_and_manage_position():
    logger.info("[PM] Position tracking initiated (stub). Add logic for TP/SL management here.")
    # Future: monitor P/L via API, dynamically close positions when conditions are hit.

# --- Main Execution ---
def main():
    logger.info("=== LIVE OPTIONS SPREAD BOT START ===")
    session = login()
    acct_data = session.get("https://api.tastytrade.com/customers/me/accounts").json()["data"]["items"][0]
    account_id = acct_data.get("id") or acct_data.get("account", {}).get("account-number")
    si_map = load_short_interest_boost()
    sorted_tickers = sorted(TICKERS, key=lambda t: si_map.get(t, 0), reverse=True)
    used_capital = 0.0
    per_trade_cap = TRADING_CAPITAL * RISK_PER_TRADE

    for t in sorted_tickers:
        boost = si_map.get(t, 0)
        if boost < MIN_SI_THRESHOLD and t not in OVERRIDE_SI_TICKERS:
            logger.info(f"Skipping {t} (SI={boost:.1f}%)")
            continue
        try:
            df = download_data(t)
            df = generate_signals(df)
        except Exception as e:
            logger.error(f"[{t}] data error: {e}")
            continue
        latest = df.iloc[-1]
        if latest['buy_signal']:
            right = 'C'
        elif latest['short_signal']:
            right = 'P'
        else:
            logger.info(f"[{t}] No trade signal, skip.")
            continue
        price = latest['close']
        atm = round(price / SPREAD_WIDTH) * SPREAD_WIDTH
        long_strike, short_strike = (atm, atm + SPREAD_WIDTH) if right == 'C' else (atm, atm - SPREAD_WIDTH)
        expiry = get_nearest_expiry(session, t)
        long_sym = find_option_symbol(session, t, expiry, long_strike, right)
        short_sym = find_option_symbol(session, t, expiry, short_strike, right)

        if not long_sym or not short_sym or " " in long_sym or " " in short_sym:
            logger.error(f"[{t}] Invalid symbol(s). Long: {long_sym}, Short: {short_sym}")
            continue

        if used_capital + per_trade_cap > TRADING_CAPITAL:
            logger.info("Capital exhausted, stopping trades.")
            break

        try:
            resp = place_spread(session, account_id, long_sym, short_sym, NET_DEBIT)
            logger.info(f"[{t}] Placed {right}-vertical {long_strike}/{short_strike} @ {expiry}")
            used_capital += per_trade_cap
        except requests.exceptions.HTTPError as e:
            logger.error(f"[{t}] order error: {e}")
            if e.response is not None:
                logger.error(f"[{t}] Tastytrade response: {e.response.text}")
        except Exception as e:
            logger.error(f"[{t}] unexpected order error: {e}")

    threading.Thread(target=track_and_manage_position, daemon=True).start()
    logger.info("=== BOT RUN COMPLETE ===")

if __name__ == "__main__":
    main()
