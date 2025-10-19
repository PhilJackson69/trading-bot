import logging
from config import risk_options as cfg

logger = logging.getLogger(__name__)

def find_viable_options_contracts(api, ticker, current_price):
    """
    Fetches available options contracts for the given ticker and filters them
    based on strategy constraints defined in config/risk_options.py.
    """
    try:
        all_contracts = api.get("/v2/options/contracts", params={
            "underlying": ticker,
            "strategy": cfg.OPTIONS_STRATEGY,
        }).json()

        viable = []
        for contract in all_contracts:
            # Basic contract filtering
            if not contract["legs"]: continue  # Skip malformed
            leg = contract["legs"][0]
            dte = contract["days_to_expiration"]
            premium = contract["ask_price"]
            strike = float(leg["strike_price"])

            if (
                cfg.MIN_DTE <= dte <= cfg.MAX_DTE and
                premium <= cfg.MAX_OPTION_PREMIUM and
                abs(strike - current_price) / current_price <= cfg.STRIKE_DISTANCE_PCT
            ):
                viable.append(contract)

        logger.info(f"✅ Found {len(viable)} viable contracts for {ticker}")
        return viable

    except Exception as e:
        logger.error(f"❌ Failed to fetch options for {ticker}: {e}")
        return []
