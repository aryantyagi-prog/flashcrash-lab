"""
Crash metrics — drawdown, spread blowout, panic count.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class CrashReport:
    max_drawdown_pct: float
    peak_price: float
    trough_price: float
    max_spread: float
    baseline_spread: float
    spread_multiplier: float
    ticks_to_recover: int | None
    panic_agents: int


def compute_metrics(
    history: pd.DataFrame,
    shock_tick: int,
    recovery_band_pct: float = 5.0,
    panic_agents: int = 0,
) -> CrashReport:
    pre = history[history["tick"] < shock_tick]
    post = history[history["tick"] >= shock_tick]

    if pre.empty:
        peak = history["mid_price"].iloc[0]
    else:
        peak = pre["mid_price"].max()

    if post.empty:
        trough = peak
    else:
        trough = post["mid_price"].min()

    max_dd = 0.0 if peak <= 0 else (peak - trough) / peak * 100.0

    baseline_spread = pre["spread"].tail(20).mean() if len(pre) >= 5 else 0.1
    max_spread = history["spread"].max()
    spread_mult = max_spread / baseline_spread if baseline_spread > 1e-6 else 1.0

    recover_target = peak * (1 - recovery_band_pct / 100.0)
    ticks_to_recover = None
    if not post.empty:
        for _, row in post.iterrows():
            if row["mid_price"] >= recover_target:
                ticks_to_recover = int(row["tick"] - shock_tick)
                break

    return CrashReport(
        max_drawdown_pct=round(max_dd, 2),
        peak_price=round(peak, 2),
        trough_price=round(trough, 2),
        max_spread=round(max_spread, 4),
        baseline_spread=round(baseline_spread, 4),
        spread_multiplier=round(spread_mult, 2),
        ticks_to_recover=ticks_to_recover,
        panic_agents=panic_agents,
    )
