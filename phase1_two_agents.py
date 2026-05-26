"""
FlashCrash Lab — Phase 1 starter: two agents, one price.
Run: python phase1_two_agents.py
"""

import random

PRICE = 100.0
TICKS = 500


def buyer_agent(price: float) -> float:
    """Buy pressure pushes price up slightly."""
    if price < 99.0:
        return +0.05
    return 0.0


def seller_agent(price: float) -> float:
    """Sell pressure pushes price down slightly."""
    if price > 101.0:
        return -0.05
    return 0.0


def noise() -> float:
    return random.uniform(-0.02, 0.02)


def main() -> None:
    price = PRICE
    history = []

    for t in range(TICKS):
        delta = buyer_agent(price) + seller_agent(price) + noise()
        price = max(0.01, price + delta)
        history.append(price)

    print(f"Start: ${PRICE:.2f}  End: ${price:.2f}")
    print(f"Min: ${min(history):.2f}  Max: ${max(history):.2f}")
    print("First 10 ticks:", [f"{p:.2f}" for p in history[:10]])


if __name__ == "__main__":
    main()
