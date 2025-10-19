# optimize.py

import os
import json
from core.data import download_data
from core.backtest import backtest
from core.signals import STRATEGY_FUNCTIONS

TICKERS = ["AAPL", "TSLA", "AMD", "NVDA", "MSFT"]

sl_atr_values = [1.0, 1.2, 1.5, 2.0]
tp_pct_values = [0.02, 0.03, 0.04, 0.05]

os.makedirs("opt_params", exist_ok=True)

for ticker in TICKERS:
    print(f"\n🔍 Optimizing SL/TP and strategy for {ticker}")
    df = download_data(ticker)

    best_result = {
        "strategy": None,
        "sl_atr": None,
        "tp_pct": None,
        "performance": float("-inf"),
        "metrics": {}
    }

    for strategy_name in STRATEGY_FUNCTIONS:
        for sl in sl_atr_values:
            for tp in tp_pct_values:
                try:
                    result = backtest(df.copy(), sl_atr=sl, tp_pct=tp, strategy_name=strategy_name)
                    score = result["total_return_pct"]

                    if score > best_result["performance"]:
                        best_result.update({
                            "strategy": strategy_name,
                            "sl_atr": sl,
                            "tp_pct": tp,
                            "performance": score,
                            "metrics": result
                        })

                except Exception as e:
                    print(f"❌ Failed: {strategy_name} SL={sl} TP={tp} — {e}")

    # Save best combo
    with open(f"opt_params/{ticker}.json", "w") as f:
        json.dump({
            "strategy": best_result["strategy"],
            "sl_atr": best_result["sl_atr"],
            "tp_pct": best_result["tp_pct"]
        }, f, indent=2)

    m = best_result["metrics"]
    print(f"✅ Best for {ticker}: {best_result['strategy']} | SL={best_result['sl_atr']} ATR, TP={int(best_result['tp_pct']*100)}%")
    print(f"   📈 Return: {m['total_return_pct']}%, Win Rate: {m['win_rate']}%, Sharpe: {m['sharpe_ratio']}, Max DD: {m['max_drawdown_pct']}%")
