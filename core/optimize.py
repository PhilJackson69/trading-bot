import numpy as np
import pandas as pd
from typing import Callable, Dict, Any

def walk_forward_optimization(
    df: pd.DataFrame,
    strategy_map: Dict[str, Callable],
    sl_atr_grid: list = [1, 1.5, 2],
    tp_pct_grid: list = [0.03, 0.04, 0.05],
    risk_per_trade: float = 0.01,
    atr_period: int = 14,
    commission: float = 0.0,
    verbose: bool = False,
) -> Dict[str, Any]:
    """
    Walk-forward optimization for multiple strategies. Returns best params/metrics for each.
    strategy_map: { 'ema': ema_signal_func, 'macd': macd_signal_func, ... }
    """
    # --- Ensure ATR ---
    if 'ATR' not in df.columns:
        high, low, close = df['high'], df['low'], df['close']
        tr = pd.concat([
            high - low,
            abs(high - close.shift()),
            abs(low - close.shift())
        ], axis=1).max(axis=1)
        df['ATR'] = tr.rolling(atr_period).mean().fillna(method='bfill')

    results_by_strategy = {}

    for strat_name, signal_func in strategy_map.items():
        df_copy = df.copy()
        # --- Generate signals for this strategy ---
        signals = signal_func(df_copy)
        if isinstance(signals, pd.DataFrame):
            for col in signals.columns:
                df_copy[col] = signals[col]
        elif isinstance(signals, dict):
            for key in signals:
                df_copy[key] = signals[key]
        else:
            raise ValueError("Signal function must return DataFrame or dict.")

        # --- Grid search ---
        best_sharpe, best_params = -np.inf, {}
        for sl_atr in sl_atr_grid:
            for tp_pct in tp_pct_grid:
                metrics = backtest_signals(
                    df_copy,
                    sl_atr=sl_atr,
                    tp_pct=tp_pct,
                    risk_per_trade=risk_per_trade,
                    commission=commission,
                )
                if verbose:
                    print(f"[{strat_name}] SL: {sl_atr}, TP: {tp_pct} | Return: {metrics['total_return']:.2f}, Sharpe: {metrics['sharpe']:.2f}")
                if metrics['sharpe'] > best_sharpe:
                    best_sharpe = metrics['sharpe']
                    best_params = {
                        'best_sl_atr': sl_atr,
                        'best_tp_pct': tp_pct,
                        'total_return': metrics['total_return'],
                        'sharpe': metrics['sharpe'],
                        'trades': metrics['trades'],
                        'win_rate': metrics['win_rate'],
                        'results': metrics,
                    }
        results_by_strategy[strat_name] = best_params
    return results_by_strategy

def backtest_signals(
    df: pd.DataFrame,
    sl_atr: float = 1.5,
    tp_pct: float = 0.04,
    risk_per_trade: float = 0.01,
    commission: float = 0.0,
    max_hold: int = 20,
) -> Dict[str, float]:
    """
    Simulates both long and short trades on signals with dynamic SL (ATR) and TP (%).
    Returns return, sharpe, # trades, winrate, P&L list.
    """
    capital = 1_000_000
    balance = capital
    returns = []
    wins, losses = 0, 0
    trades = 0

    for idx, row in df.iterrows():
        # --- Long ---
        if row.get('Buy_Signal', False):
            entry = row['close']
            atr = row.get('ATR', 1)
            sl = entry - sl_atr * atr
            tp = entry + tp_pct * entry
            risk_amt = balance * risk_per_trade
            qty = risk_amt / max(entry - sl, 1e-6)
            pnl, exited = None, False

            for j in range(idx + 1, min(idx + max_hold, len(df))):
                high = df.iloc[j]['high']
                low = df.iloc[j]['low']
                # Take profit first if both hit
                if high >= tp:
                    pnl = (tp - entry) * qty - commission
                    exited = True
                    break
                elif low <= sl:
                    pnl = (sl - entry) * qty - commission
                    exited = True
                    break
            if not exited:
                # Exit at last available close
                pnl = (df.iloc[min(idx + max_hold, len(df)-1)]['close'] - entry) * qty - commission
            returns.append(pnl / capital)
            trades += 1
            if pnl > 0: wins += 1
            else: losses += 1

        # --- Short ---
        if row.get('Short_Signal', False):
            entry = row['close']
            atr = row.get('ATR', 1)
            sl = entry + sl_atr * atr
            tp = entry - tp_pct * entry
            risk_amt = balance * risk_per_trade
            qty = risk_amt / max(sl - entry, 1e-6)
            pnl, exited = None, False

            for j in range(idx + 1, min(idx + max_hold, len(df))):
                high = df.iloc[j]['high']
                low = df.iloc[j]['low']
                # Take profit first if both hit
                if low <= tp:
                    pnl = (entry - tp) * qty - commission
                    exited = True
                    break
                elif high >= sl:
                    pnl = (entry - sl) * qty - commission
                    exited = True
                    break
            if not exited:
                # Exit at last available close
                pnl = (entry - df.iloc[min(idx + max_hold, len(df)-1)]['close']) * qty - commission
            returns.append(pnl / capital)
            trades += 1
            if pnl > 0: wins += 1
            else: losses += 1

    # Portfolio metrics
    returns = np.array(returns)
    total_return = returns.sum()
    sharpe = (returns.mean() / (returns.std() + 1e-9)) * np.sqrt(252) if len(returns) > 1 else 0
    win_rate = wins / trades if trades > 0 else 0

    return {
        'total_return': total_return,
        'sharpe': sharpe,
        'trades': trades,
        'win_rate': win_rate,
        'returns': returns
    }

