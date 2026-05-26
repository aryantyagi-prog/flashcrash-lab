"""
Market simulator — runs agents each tick, records history.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

import pandas as pd

from flashcrash.agents import Agent, build_population
from flashcrash.order_book import OrderBook
from flashcrash.shocks import (
    apply_global_panic,
    apply_liquidity_pull,
    apply_whale_sell,
    reset_agents,
)


@dataclass
class SimulationResult:
    history: pd.DataFrame
    shock_tick: int
    shock_type: str


@dataclass
class MarketSimulator:
    agents: list[Agent] = field(default_factory=lambda: build_population())
    book: OrderBook = field(default_factory=OrderBook)
    initial_mid: float = 100.0

    def seed_book(self) -> None:
        mid = self.initial_mid
        for i, a in enumerate(self.agents[:20]):
            if i % 2 == 0:
                self.book.add_limit("bid", mid - 0.2, 2.0, a.agent_id)
            else:
                self.book.add_limit("ask", mid + 0.2, 2.0, a.agent_id)

    def run(
        self,
        ticks: int = 800,
        shock_at: int = 400,
        shock_type: str = "panic",
        whale_qty: float = 80.0,
    ) -> SimulationResult:
        random.seed(42)
        reset_agents(self.agents)
        self.book = OrderBook()
        self.seed_book()

        rows: list[dict] = []
        price_history: list[float] = [self.initial_mid]
        panic_count = 0

        for tick in range(ticks):
            if tick == shock_at:
                if shock_type == "whale":
                    apply_whale_sell(self.book, whale_qty, "whale_0", tick)
                elif shock_type == "liquidity":
                    apply_liquidity_pull(self.agents, fraction_off=0.75)
                elif shock_type == "panic":
                    panic_count = apply_global_panic(self.agents, panic_fraction=0.65)
                    apply_liquidity_pull(self.agents, fraction_off=0.5)
                elif shock_type == "combo":
                    panic_count = apply_global_panic(self.agents, panic_fraction=0.7)
                    apply_liquidity_pull(self.agents, fraction_off=0.8)
                    apply_whale_sell(self.book, whale_qty * 0.5, "whale_0", tick)

            random.shuffle(self.agents)
            mid = self.book.mid_price(self.initial_mid)
            self.book.prune_far_from_mid(mid, max_distance=1.25)

            # Subsample agents per tick for speed (still 240 registered)
            step = max(1, len(self.agents) // 80)
            for agent in self.agents[::step]:
                agent.act(self.book, mid, price_history, tick)

            snap = self.book.snapshot(tick, fallback_mid=self.initial_mid)
            mid = snap.mid_price
            price_history.append(mid)

            panic_n = sum(1 for a in self.agents if a.mode.value == "panic")
            off_n = sum(1 for a in self.agents if a.mode.value == "off")

            rows.append(
                {
                    "tick": tick,
                    "mid_price": mid,
                    "spread": snap.spread,
                    "best_bid": snap.best_bid,
                    "best_ask": snap.best_ask,
                    "bid_depth": self.book.total_bid_depth(),
                    "ask_depth": self.book.total_ask_depth(),
                    "panic_agents": panic_n,
                    "offline_mms": off_n,
                    "shock_active": tick >= shock_at,
                }
            )

        df = pd.DataFrame(rows)
        return SimulationResult(history=df, shock_tick=shock_at, shock_type=shock_type)
