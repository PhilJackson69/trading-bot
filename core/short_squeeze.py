# core/short_squeeze.py

import requests
import os
from dotenv import load_dotenv

load_dotenv()

FMP_API_KEY = os.getenv("FMP_API_KEY")


def detect_short_squeeze(ticker):
    try:
        url = f"https://financialmodelingprep.com/api/v4/short_interest/{ticker}?apikey={FMP_API_KEY}"
        response = requests.get(url)
        data = response.json()

        if not data or 'shortInterest' not in data[0]:
            print(f"[WARN] No short interest data for {ticker}")
            return False

        recent = data[0]  # most recent entry
        short_float = recent.get("shortFloat", 0)
        short_ratio = recent.get("shortRatio", 0)
        days_to_cover = recent.get("daysToCover", 0)

        print(f"[SHORT SQUEEZE DEBUG] {ticker}: short_float={short_float}, short_ratio={short_ratio}, days_to_cover={days_to_cover}")

        # Basic short squeeze criteria
        if short_float > 0.15 and short_ratio > 5 and days_to_cover > 3:
            return True

    except Exception as e:
        print(f"[ERROR] Short squeeze check failed for {ticker}: {e}")

    return False
