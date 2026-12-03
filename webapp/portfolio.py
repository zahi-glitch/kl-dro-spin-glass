"""Robust portfolio page: how much to trust past returns, the adversary's reweighting, and 26 years of results."""
from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from evaria.backtest import FULL_HISTORY, Strategy
from evaria.dro import worst_case_mean_variance

from . import common

GAMMA, TAU = 0.05, 0.1
RHOS = [0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5]


@st.cache_data(show_spinner=False, max_entries=32)
def weights(rho: float, gamma: float):
    R = common.stock_returns().iloc[-504:]
    out = {}
    for name, kind in [("Markowitz", "markowitz"), ("Minimum variance", "minvar"),
                       ("Robust mean-variance", "robust_mv")]:
        out[name] = Strategy(name, kind, gamma=gamma, rho=rho, tau=TAU).weights(R.to_numpy())
    x = out["Robust mean-variance"]
    loss = -(R.to_numpy() @ x)
    wc = worst_case_mean_variance(loss, gamma, TAU, rho, check_primal=False)
    tilt = pd.DataFrame({"date": R.index, "loss": loss, "weight": wc.weights * len(loss)})
    return out, tilt, wc.m, wc.phase


def render() -> None:
    common.header("Robust portfolio",
                  "Markowitz trusts past average returns fully; minimum variance ignores them. A KL budget ρ sets "
                  "how much to distrust them, and the worst case is computed exactly.")

    with st.container(border=True):
        c1, c2 = st.columns(2)
        rho = c1.select_slider("Distrust of past returns (KL budget ρ per day)", RHOS, value=0.05,
                               help="0 would be Markowitz; large ρ approaches minimum variance.")
        gamma = c2.select_slider("Risk aversion γ", [0.01, 0.02, 0.05, 0.1, 0.2], value=0.05)

    with st.spinner("Solving the robust portfolio…"):
        w, tilt, m, phase = weights(rho, gamma)

    st.subheader("Portfolios from the last two years of data (to April 2018)")
    d = pd.DataFrame(w, index=FULL_HISTORY).reset_index(names="stock").melt(
        id_vars="stock", var_name="portfolio", value_name="weight")
    chart = alt.Chart(d).mark_bar().encode(
        x=alt.X("stock:N", title=None, sort=FULL_HISTORY), xOffset="portfolio:N",
        y=alt.Y("weight:Q", axis=alt.Axis(format="%"), title="weight"),
        color=alt.Color("portfolio:N", scale=alt.Scale(domain=list(w), range=[common.GOLD, common.TEAL, common.GARNET]),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["portfolio", "stock", alt.Tooltip("weight:Q", format=".1%")])
    st.altair_chart(chart.properties(height=300), use_container_width=True)

    st.subheader("Where the adversary looks: the tilted days")
    c1, c2 = st.columns([1.6, 1])
    sc = alt.Chart(tilt).mark_circle(size=22, opacity=0.6).encode(
        x=alt.X("loss:Q", title="daily loss of the robust portfolio, %"),
        y=alt.Y("weight:Q", title="worst-case weight (1 = as in the data)"),
        color=alt.condition(alt.datum.weight > 1, alt.value(common.GARNET), alt.value(common.MIST)),
        tooltip=[alt.Tooltip("date:T"), alt.Tooltip("loss:Q", format=".2f"), alt.Tooltip("weight:Q", format=".2f")])
    c1.altair_chart(sc.properties(height=300), use_container_width=True)
    top = tilt.sort_values("weight", ascending=False).head(8).assign(
        date=lambda t: t["date"].dt.strftime("%d %b %Y"), loss=lambda t: t["loss"].round(2),
        weight=lambda t: t["weight"].round(2))
    c2.dataframe(top.rename(columns={"loss": "loss %", "weight": "weight ×"}), hide_index=True,
                 use_container_width=True)
    up = (tilt["weight"] > 1).mean()
    common.note(f"Within the KL budget the adversary reweights the 504 days: the bigger the loss, the more weight it "
                f"gets (an exponential tilt), and gains count less. {up:.0%} of the days gain weight. "
                f"Parisi parameter m* = {m:.2f} "
                f"({'the budget binds' if phase == 'binding' else 'the budget is slack'}).")

    st.subheader("26 years out of sample")
    bt = common.load_json("backtest/results.json")
    rows = []
    for name, met in bt["metrics"].items():
        rows.append({"strategy": name, "annual return": common.pct(met["annual return"], 1),
                     "volatility": common.pct(met["annual volatility"], 1), "Sharpe": f"{met['Sharpe (rf = 0)']:.2f}",
                     "max drawdown": common.pct(met["max drawdown"], 1),
                     "turnover / month": f"{met['turnover / rebalance']:.2f}"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    st.image(str(common.RESULTS / "backtest" / "equity.png"), use_container_width=True)
    s = bt["speed"]
    st.markdown(
        f"**Exact and fast.** On the last {s['rebalances']} monthly rebalances the robust backtest took "
        f"{s['backtest_dual_s']:.1f} s with the Parisi-type dual and {s['backtest_conic_s']:.0f} s with a generic conic "
        f"solver (CVXPY + Clarabel), with the same portfolios. One worst case costs "
        f"{min(s['dual_ms']):.0f}–{max(s['dual_ms']):.0f} ms whatever the window. "
        f"[Breakdown]({common.REPO}/blob/main/results/backtest/speed_breakdown.md)")
    common.note("Walk-forward on 10 US stocks, monthly rebalancing on the previous 504 days, long-only, 10 bps costs. "
                "Limits: survivorship bias, one dataset, zero risk-free rate. Educational, not investment advice.")
