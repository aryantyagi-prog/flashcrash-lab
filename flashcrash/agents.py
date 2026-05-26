"""
Trading agents — market maker, momentum, noise.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum

from flashcrash.order_book import OrderBook, Side


class AgentMode(str, Enum):
    NORMAL = "normal"
    PANIC = "panic"
    OFF = "off"  # liquidity pulled


class AgentType(str, Enum):
    MARKET_MAKER = "market_maker"
    MOMENTUM = "momentum"
    NOISE = "noise"


@dataclass
class Agent:
    agent_id: str
    agent_type: AgentType
    cash: float
    inventory: float
    mode: AgentMode = AgentMode.NORMAL

    def act(self, book: OrderBook, mid: float, price_history: list[float], tick: int) -> None:
        if self.mode == AgentMode.OFF:
            return

        if self.agent_type == AgentType.MARKET_MAKER:
            self._act_market_maker(book, mid)
        elif self.agent_type == AgentType.MOMENTUM:
            self._act_momentum(book, mid, price_history)
        else:
            self._act_noise(book, mid, tick)

    def _act_market_maker(self, book: OrderBook, mid: float) -> None:
        spread = 0.15 if self.mode == AgentMode.NORMAL else 0.75
        size = 2.0 if self.mode == AgentMode.NORMAL else 0.3
        book.add_limit("bid", mid - spread / 2, size, self.agent_id)
        book.add_limit("ask", mid + spread / 2, size, self.agent_id)

    def _act_momentum(self, book: OrderBook, mid: float, price_history: list[float]) -> None:
        if len(price_history) < 5:
            return
        ret = price_history[-1] - price_history[-5]
        size = 1.5

        if self.mode == AgentMode.PANIC:
            book.add_limit("ask", mid - 0.05, size * 3, self.agent_id)
            return

        if ret > 0.08:
            book.add_limit("bid", mid + 0.02, size, self.agent_id)
        elif ret < -0.08:
            book.add_limit("ask", mid - 0.02, size, self.agent_id)

    def _act_noise(self, book: OrderBook, mid: float, tick: int) -> None:
        if tick % 11 != 0:
            return
        side: Side = "bid" if random.random() < 0.5 else "ask"
        offset = 0.1 if side == "bid" else -0.1
        book.add_limit(side, mid + offset, 0.5, self.agent_id)


def build_population(
    n_market_makers: int = 40,
    n_momentum: int = 120,
    n_noise: int = 80,
) -> list[Agent]:
    agents: list[Agent] = []
    i = 0
    for _ in range(n_market_makers):
        agents.append(
            Agent(f"mm_{i}", AgentType.MARKET_MAKER, cash=10_000, inventory=0)
        )
        i += 1
    for _ in range(n_momentum):
        agents.append(
            Agent(f"mom_{i}", AgentType.MOMENTUM, cash=10_000, inventory=0)
        )
        i += 1
    for _ in range(n_noise):
        agents.append(Agent(f"noise_{i}", AgentType.NOISE, cash=10_000, inventory=0))
        i += 1
    return agents
