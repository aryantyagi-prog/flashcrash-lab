# FlashCrash Lab

Agent-based limit-order-book market simulator with **240+ heterogeneous traders**, liquidity shocks, and systemic-risk metrics.

Built by [Aryan Tyagi](https://github.com/aryantyagi-prog) — portfolio project for exploring market microstructure (educational demo, not trading advice).

[![Streamlit App](https://static.streamlit.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://share.streamlit.io)

## Demo

```bash
pip install -r requirements.txt
streamlit run app.py
```

CLI batch run:

```bash
python run_cli.py
```

## Features

- Limit-order book with bid/ask depth and spread tracking
- Agent types: market makers, momentum traders, noise traders
- Shock modes: **panic**, **whale sell**, **liquidity pull**, **combo**
- Metrics: max drawdown %, spread blowout multiplier, recovery time
- Interactive **Streamlit + Plotly** dashboard with CSV export

## Architecture

```
flashcrash/
  order_book.py   # Matching engine
  agents.py       # Agent behaviors
  shocks.py       # Shock injectors
  market.py       # Simulation loop
  metrics.py      # Risk metrics
app.py            # Streamlit UI
run_cli.py        # Terminal runner
```

## Interview pitch

> I built FlashCrash Lab — an agent-based market simulator on a limit order book. I inject panic and liquidity shocks and measure drawdown and spread blowout in real time, inspired by flash-crash microstructure risk.

## License

MIT
