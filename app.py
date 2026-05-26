"""
FlashCrash Lab — Streamlit dashboard
Run: streamlit run app.py
"""

from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from flashcrash.market import MarketSimulator
from flashcrash.metrics import compute_metrics

st.set_page_config(
    page_title="FlashCrash Lab",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #0e1117; }
    h1, h2, h3, label { color: #e8e8e8 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("FlashCrash Lab")
st.caption(
    "Agent-based market simulator · Order book · Liquidity shocks · "
    "Educational demo only — not financial advice."
)

with st.sidebar:
    st.header("Simulation")
    ticks = st.slider("Total ticks", 400, 2000, 900, 100)
    shock_at = st.slider("Shock at tick", 100, ticks - 100, ticks // 2, 50)
    shock_type = st.selectbox(
        "Shock type",
        ["panic", "combo", "whale", "liquidity"],
        format_func=lambda x: {
            "panic": "Global panic (momentum sell + MM pull)",
            "combo": "COMBO: panic + liquidity + whale",
            "whale": "Whale market sell",
            "liquidity": "Liquidity pull (MMs stop quoting)",
        }[x],
    )
    whale_qty = st.slider("Whale sell size", 20.0, 200.0, 90.0, 10.0)
    n_mm = st.slider("Market makers", 10, 80, 40, 5)
    n_mom = st.slider("Momentum traders", 40, 200, 120, 10)
    n_noise = st.slider("Noise traders", 20, 120, 80, 10)
    run = st.button("Run simulation", type="primary", use_container_width=True)

if run or "result" not in st.session_state:
    with st.spinner("Simulating 300+ agents..."):
        sim = MarketSimulator()
        from flashcrash.agents import build_population

        sim.agents = build_population(n_mm, n_mom, n_noise)
        result = sim.run(
            ticks=ticks,
            shock_at=shock_at,
            shock_type=shock_type,
            whale_qty=whale_qty,
        )
        report = compute_metrics(
            result.history,
            shock_tick=result.shock_tick,
            panic_agents=int(result.history["panic_agents"].max()),
        )
        st.session_state["result"] = result
        st.session_state["report"] = report
        st.session_state["n_agents"] = len(sim.agents)

if "result" in st.session_state:
    result = st.session_state["result"]
    report = st.session_state["report"]
    df = result.history

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Max drawdown", f"{report.max_drawdown_pct}%")
    c2.metric("Spread blowout", f"{report.spread_multiplier}×")
    c3.metric("Peak → trough", f"${report.peak_price} → ${report.trough_price}")
    recover = (
        f"{report.ticks_to_recover} ticks"
        if report.ticks_to_recover is not None
        else "No recovery in window"
    )
    c4.metric("Recovery (5% band)", recover)

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.65, 0.35],
        vertical_spacing=0.06,
        subplot_titles=("Mid price", "Bid-ask spread"),
    )

    fig.add_trace(
        go.Scatter(
            x=df["tick"],
            y=df["mid_price"],
            mode="lines",
            name="Mid price",
            line=dict(color="#00d4aa", width=2),
        ),
        row=1,
        col=1,
    )
    fig.add_vline(
        x=result.shock_tick,
        line_dash="dash",
        line_color="#ff4b4b",
        annotation_text="SHOCK",
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Scatter(
            x=df["tick"],
            y=df["spread"],
            mode="lines",
            name="Spread",
            line=dict(color="#ffa500", width=1.5),
            fill="tozeroy",
        ),
        row=2,
        col=1,
    )

    fig.update_layout(
        template="plotly_dark",
        height=520,
        margin=dict(l=40, r=40, t=60, b=40),
        showlegend=False,
        paper_bgcolor="#0e1117",
        plot_bgcolor="#1a1f2e",
    )
    fig.update_xaxes(title_text="Tick", row=2, col=1)
    fig.update_yaxes(title_text="Price ($)", row=1, col=1)
    fig.update_yaxes(title_text="Spread ($)", row=2, col=1)

    st.plotly_chart(fig, use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        st.subheader("Panic & liquidity")
        st.line_chart(
            df.set_index("tick")[["panic_agents", "offline_mms"]],
            color=["#ff4b4b", "#888"],
        )
    with c6:
        st.subheader("Order book depth")
        st.line_chart(
            df.set_index("tick")[["bid_depth", "ask_depth"]],
            color=["#00d4aa", "#ff6b6b"],
        )

    with st.expander("Export data"):
        st.download_button(
            "Download CSV",
            df.to_csv(index=False),
            file_name="flashcrash_run.csv",
            mime="text/csv",
        )

    st.info(
        f"Shock: **{result.shock_type}** at tick **{result.shock_tick}** · "
        f"Agents: {st.session_state.get('n_agents', '—')} · "
        "Use for portfolio demo video."
    )
else:
    st.warning("Adjust settings in the sidebar, then click **Run simulation**.")
