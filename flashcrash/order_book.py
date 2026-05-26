"""
Double-auction order book (limit orders).
Phase 2 core — matches bids/asks when they cross.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Side = Literal["bid", "ask"]


@dataclass(order=True)
class Order:
    """Lower price sorts first for asks; we use separate lists for bids/asks."""

    price: float
    quantity: float
    side: Side
    agent_id: str
    order_id: int


@dataclass
class Trade:
    price: float
    quantity: float
    buyer_id: str
    seller_id: str
    tick: int


@dataclass
class BookSnapshot:
    tick: int
    mid_price: float
    best_bid: float | None
    best_ask: float | None
    spread: float
    last_trade_price: float | None


class OrderBook:
    def __init__(self) -> None:
        self.bids: list[Order] = []  # sorted high → low
        self.asks: list[Order] = []  # sorted low → high
        self._next_id = 1
        self.last_trade_price: float | None = None
        self.trades: list[Trade] = []

    def _sort_book(self) -> None:
        self.bids.sort(key=lambda o: o.price, reverse=True)
        self.asks.sort(key=lambda o: o.price)

    def add_limit(self, side: Side, price: float, quantity: float, agent_id: str) -> list[Trade]:
        if quantity <= 0:
            return []

        order = Order(
            price=round(price, 4),
            quantity=quantity,
            side=side,
            agent_id=agent_id,
            order_id=self._next_id,
        )
        self._next_id += 1

        if side == "bid":
            self.bids.append(order)
        else:
            self.asks.append(order)
        self._sort_book()
        return self._match_all()

    def add_market_sell(self, quantity: float, agent_id: str, tick: int) -> list[Trade]:
        """Hit best bids down to quantity (whale dump)."""
        trades: list[Trade] = []
        remaining = quantity
        self._sort_book()

        while remaining > 1e-9 and self.bids:
            best = self.bids[0]
            fill = min(remaining, best.quantity)
            trades.append(
                Trade(
                    price=best.price,
                    quantity=fill,
                    buyer_id=best.agent_id,
                    seller_id=agent_id,
                    tick=tick,
                )
            )
            self.last_trade_price = best.price
            remaining -= fill
            best.quantity -= fill
            if best.quantity <= 1e-9:
                self.bids.pop(0)

        return trades

    def _match_all(self) -> list[Trade]:
        trades: list[Trade] = []
        self._sort_book()

        while self.bids and self.asks and self.bids[0].price >= self.asks[0].price:
            bid = self.bids[0]
            ask = self.asks[0]
            fill_qty = min(bid.quantity, ask.quantity)
            trade_price = (bid.price + ask.price) / 2.0

            trades.append(
                Trade(
                    price=trade_price,
                    quantity=fill_qty,
                    buyer_id=bid.agent_id,
                    seller_id=ask.agent_id,
                    tick=-1,
                )
            )
            self.last_trade_price = trade_price
            bid.quantity -= fill_qty
            ask.quantity -= fill_qty

            if bid.quantity <= 1e-9:
                self.bids.pop(0)
            if ask.quantity <= 1e-9:
                self.asks.pop(0)

        self.trades.extend(trades)
        return trades

    def best_bid(self) -> float | None:
        return self.bids[0].price if self.bids else None

    def best_ask(self) -> float | None:
        return self.asks[0].price if self.asks else None

    def mid_price(self, fallback: float = 100.0) -> float:
        bid = self.best_bid()
        ask = self.best_ask()
        if bid is not None and ask is not None:
            return (bid + ask) / 2.0
        if self.last_trade_price is not None:
            return self.last_trade_price
        if bid is not None:
            return bid
        if ask is not None:
            return ask
        return fallback

    def spread(self) -> float:
        bid = self.best_bid()
        ask = self.best_ask()
        if bid is not None and ask is not None:
            return max(0.0, ask - bid)
        return 0.0

    def snapshot(self, tick: int, fallback_mid: float = 100.0) -> BookSnapshot:
        return BookSnapshot(
            tick=tick,
            mid_price=self.mid_price(fallback_mid),
            best_bid=self.best_bid(),
            best_ask=self.best_ask(),
            spread=self.spread(),
            last_trade_price=self.last_trade_price,
        )

    def total_bid_depth(self) -> float:
        return sum(o.quantity for o in self.bids)

    def total_ask_depth(self) -> float:
        return sum(o.quantity for o in self.asks)

    def prune_far_from_mid(self, mid: float, max_distance: float = 1.5) -> None:
        """Keep book size bounded so long simulations stay fast."""
        self.bids = [o for o in self.bids if mid - o.price <= max_distance]
        self.asks = [o for o in self.asks if o.price - mid <= max_distance]
        self._sort_book()
