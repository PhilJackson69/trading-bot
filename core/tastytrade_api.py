import requests
import logging

BASE_URL = "https://api.tastytrade.com"
USER_AGENT = "tastytrade-api-client/1.0"

def login(email, password):
    url = f"{BASE_URL}/sessions"
    headers = {
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT
    }
    payload = {"login": email, "password": password}
    resp = requests.post(url, json=payload, headers=headers)
    if resp.status_code not in (200, 201):
        raise RuntimeError(f"Login failed: {resp.status_code} - {resp.text}")

    token = resp.json().get("data", {}).get("session-token")
    if not token:
        raise RuntimeError("Login failed: session-token missing")

    sess = requests.Session()
    sess.headers.update({
        "Authorization": token,
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT
    })
    return sess

def get_account_number(sess):
    url = f"{BASE_URL}/customers/me/accounts"
    resp = sess.get(url)
    if resp.status_code != 200:
        raise RuntimeError(f"Failed to fetch accounts: {resp.status_code} - {resp.text}")
    items = resp.json().get("data", {}).get("items", [])
    if not items:
        raise RuntimeError("No accounts found")
    return items[0]["account"]["account-number"]

def get_option_expirations(sess, symbol):
    url = f"{BASE_URL}/instruments/options/expirations/{symbol}?include-weeklys=true"
    resp = sess.get(url)
    if resp.status_code == 404:
        logging.warning(f"[{symbol}] Not optionable (404)")
        return None
    if resp.status_code != 200:
        logging.error(f"[{symbol}] Failed to fetch expirations: {resp.status_code} - {resp.text}")
        return []
    return resp.json().get("data", [])

def get_option_symbol(sess, symbol, expiry, strike, call_put):
    url = f"{BASE_URL}/instruments/option-symbols/{symbol}?type=standard&from-date={expiry}&to-date={expiry}"
    resp = sess.get(url)
    if resp.status_code != 200:
        logging.error(f"[{symbol}] Failed to resolve option symbol: {resp.status_code} - {resp.text}")
        return None

    contracts = resp.json().get("data", [])
    for contract in contracts:
        if (
            contract["strike-price"] == float(strike)
            and contract["expiration-date"] == expiry
            and contract["call-put"] == call_put.upper()
        ):
            return contract["symbol"]

    return None

def place_order(sess, acct, legs):
    url = f"{BASE_URL}/accounts/{acct}/orders"
    order_payload = {
        "time-in-force": "Day",
        "order-type": "Net Debit",
        "price": "1.00",  # fixed dummy value
        "price-effect": "Debit",
        "legs": legs
    }

    logging.debug(f"[ORDER DEBUG] Submitting order to {url}")
    logging.debug(f"[ORDER DEBUG] Payload: {order_payload}")

    resp = sess.post(url, json=order_payload)
    if resp.status_code != 201:
        logging.error(f"Order failed: {resp.status_code} - {resp.text}")
        logging.error(f"Payload: {order_payload}")
        raise RuntimeError(f"Order failed: {resp.status_code} - {resp.text}")

    return resp.json()
