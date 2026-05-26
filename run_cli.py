"""CLI run — no Streamlit required. python run_cli.py"""

from flashcrash.market import MarketSimulator
from flashcrash.metrics import compute_metrics


def main() -> None:
    sim = MarketSimulator()
    result = sim.run(ticks=900, shock_at=450, shock_type="combo", whale_qty=90)
    report = compute_metrics(result.history, shock_tick=result.shock_tick)

    print("FlashCrash Lab — CLI run")
    print(f"Shock: {result.shock_type} @ tick {result.shock_tick}")
    print(f"Max drawdown: {report.max_drawdown_pct}%")
    print(f"Spread multiplier: {report.spread_multiplier}x")
    print(f"Peak ${report.peak_price} -> trough ${report.trough_price}")
    print(f"Recovery ticks: {report.ticks_to_recover}")
    print(f"Rows logged: {len(result.history)}")


if __name__ == "__main__":
    main()
