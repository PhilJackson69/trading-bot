import os
import logging
import datetime
from core.optimize import walk_forward_optimize

logger = logging.getLogger(__name__)

def auto_reoptimize_all(tickers, interval='1d', lookback_days=90):
    today = datetime.date.today().isoformat()
    log_path = f"logs/reoptimize_{today}.log"
    os.makedirs("logs", exist_ok=True)

    with open(log_path, "w") as log_file:
        for ticker in tickers:
            try:
                logger.info(f"🔁 Re-optimizing {ticker}...")
                log_file.write(f"🔁 Re-optimizing {ticker}...\n")

                best_sl_atr, best_tp_pct = walk_forward_optimize(
                    ticker,
                    interval=interval,
                    lookback_days=lookback_days
                )

                with open(f"config/params/{ticker}.txt", "w") as f:
                    f.write(f"{best_sl_atr},{best_tp_pct}\n")

                logger.info(f"✅ {ticker} optimized: SL_ATR={best_sl_atr}, TP_PCT={best_tp_pct}")
                log_file.write(f"✅ {ticker} optimized: SL_ATR={best_sl_atr}, TP_PCT={best_tp_pct}\n")

            except Exception as e:
                error_msg = f"❌ Failed to optimize {ticker}: {e}"
                logger.error(error_msg)
                log_file.write(error_msg + "\n")

        logger.info("✅ Re-optimization complete for all tickers.")
