import os
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from .logger import logger

os.makedirs("logs", exist_ok=True)


def find_atm_option(api, ticker, expiry_days, option_type):
    stock = yf.Ticker(ticker)
    spot = stock.history(period="1d")["Close"].iloc[-1]
    expiries = stock.options
    logger.debug(f"{ticker} expiries: {expiries}")

    for expiry in expiries[:3]:
        chain = stock.option_chain(expiry)
        options = chain.calls if option_type == "call" else chain.puts
        logger.debug(f"Option chain ({option_type}) head:\n{options.head()}\n")

        valid_contracts = options[(options["strike"] >= spot * 0.85) & (options["strike"] <= spot * 1.15)]
        if not valid_contracts.empty:
            atm = valid_contracts.iloc[(valid_contracts["strike"] - spot).abs().argsort()[:1]]
            ask = atm["ask"].values[0]
            if pd.isna(ask) or ask == 0.0:
                logger.debug(f"[DEBUG] No valid ask price for option {atm['contractSymbol'].values[0]}")
                continue
            logger.debug(f"[DEBUG] ATM valid option row:\n{atm}\n")
            return atm["contractSymbol"].values[0], atm["strike"].values[0], expiry, ask

    logger.debug(f"[DEBUG] No valid contracts found for {ticker} in first 3 expiries (within 15% of spot).")
    return None, None, None, None


def log_option_trade(ticker, option_type, expiry, strike, action, contracts, ask_price, total_cost, entry_time, exit_time, asset_class, balance, status, notes):
    log_path = "logs/option_trades.csv"
    log_exists = os.path.isfile(log_path)
    row = {
        "timestamp": datetime.now(),
        "ticker": ticker,
        "option_type": option_type,
        "expiry": expiry,
        "strike": strike,
        "action": action,
        "contracts": contracts,
        "ask_price": ask_price,
        "total_cost": total_cost,
        "entry_time": entry_time,
        "exit_time": exit_time,
        "asset_class": asset_class,
        "account_balance": balance,
        "status": status,
        "notes": notes
    }
    df = pd.DataFrame([row])
    df.to_csv(log_path, mode='a', index=False, header=not log_exists)
    logger.info(f"Trade Log | {ticker} | {option_type} | {expiry} | Strike {strike} | {action} | Contracts: {contracts} | Ask: {ask_price} | Cost: {total_cost} | Status: {status} | Notes: {notes}")


def execute_quant_option_trade(
    api,
    ticker: str,
    direction: str,       # 'call' or 'put'
    max_risk: float,
    balance: float,
    expiry_days: int = 7,
    scale_up: bool = False
):
    option_type = direction
    action = "buy_to_open"
    option_symbol, strike, expiry, ask_price = find_atm_option(api, ticker, expiry_days, option_type)
    if not option_symbol or not ask_price:
        log_option_trade(ticker, option_type, '', '', action, 0, '', '', '', '', 'options', balance, 'fail', "No option found")
        return False

    contracts = int(max_risk // (ask_price * 100))
    if contracts < 1:
        log_option_trade(ticker, option_type, expiry, strike, action, 0, ask_price, 0, '', '', 'options', balance, 'fail', "Too expensive for risk")
        return False

    total_cost = contracts * ask_price * 100

    if scale_up and balance > 900:
        contracts = max(contracts, int(1.2 * contracts))

    log_option_trade(
        ticker, option_type, expiry, strike, action, contracts,
        ask_price, total_cost, '', '', 'options', balance, 'placed', f"Order for {option_symbol}"
    )
    logger.info(f"{action.upper()} {option_type.upper()} {contracts}x {option_symbol} @ ${ask_price:.2f} (total ${total_cost:.2f})")

    return {
        "option_symbol": option_symbol,
        "contracts": contracts,
        "entry_price": ask_price,
        "ticker": ticker,
        "option_type": option_type,
        "expiry": expiry,
        "strike": strike
    }
