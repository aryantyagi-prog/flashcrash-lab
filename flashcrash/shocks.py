"""
Market shocks — whale sell, liquidity pull, global panic.
"""

from __future__ import annotations

from flashcrash.agents import Agent, AgentMode, AgentType
from flashcrash.order_book import OrderBook


def apply_whale_sell(book: OrderBook, quantity: float, agent_id: str, tick: int) -> None:
    book.add_market_sell(quantity, agent_id, tick)


def apply_liquidity_pull(agents: list[Agent], fraction_off: float = 0.7) -> int:
    """Market makers stop quoting — classic flash crash ingredient."""
    count = 0
    for a in agents:
        if a.agent_type == AgentType.MARKET_MAKER:
            if count / max(1, sum(1 for x in agents if x.agent_type == AgentType.MARKET_MAKER)) < fraction_off:
                a.mode = AgentMode.OFF
                count += 1
    return count


def apply_global_panic(agents: list[Agent], panic_fraction: float = 0.6) -> int:
    """Momentum traders switch to sell-only panic mode."""
    moms = [a for a in agents if a.agent_type == AgentType.MOMENTUM]
    n_panic = int(len(moms) * panic_fraction)
    for a in moms[:n_panic]:
        a.mode = AgentMode.PANIC
    return n_panic


def reset_agents(agents: list[Agent]) -> None:
    for a in agents:
        a.mode = AgentMode.NORMAL
