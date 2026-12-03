"""Overview page: what EVaRia is, the headline results, and the one idea behind it."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from . import common


def render() -> None:
    st.image(str(common.ASSETS / "evaria-logo.png"), width=360)
    st.markdown(
        f"<p style='font-size:1.35rem;color:{common.INK};margin:0.4rem 0 0.2rem'>"
        "Risk under the worst plausible tilt.</p>"
        f"<p style='font-size:1.02rem;color:{common.SLATE}'>Tail-risk measures that know how much to distrust "
        "their own data, credit losses seen once in ten thousand years, and portfolios built for the bad days: "
        "computed exactly, backtested, and tracked live.</p>", unsafe_allow_html=True)

    risk, credit, bt = common.load_json("risk/results.json"), common.load_json("credit/results.json"), \
        common.load_json("backtest/results.json")
    hist = risk["report"]["historical"]["VaR 99%"]
    rob = bt["metrics"]["Robust mean-variance (KSS23 dual)"]
    speed = bt["speed"]

    c1, c2, c3, c4 = st.columns(4)
    with c1.container(border=True):
        st.markdown("**📉 Market risk**")
        st.metric("historical VaR 99% exceeded", f"{int(hist['exceptions'])}×",
                  f"{int(hist['exceptions'] - hist['expected']):+d} vs {hist['expected']:.0f} promised",
                  delta_color="inverse")
        st.caption("1990–2018. Volatility filtering fixes the timing, the model-risk bound fixes the level.")
    with c2.container(border=True):
        st.markdown("**🏦 Credit risk**")
        st.metric("variance reduction at 99.99%", f"{credit['rare']['variance_reduction']:,.0f}×")
        st.caption("Importance sampling by exponential tilting, against plain Monte Carlo, for a 500-loan book.")
    with c3.container(border=True):
        st.markdown("**⚖️ Robust portfolio**")
        st.metric("Sharpe ratio, 26 years", f"{rob['Sharpe (rf = 0)']:.2f}", "vs 0.94 min. variance")
        st.caption(f"Exact dual: {speed['backtest_conic_s'] / speed['backtest_dual_s']:.0f}× faster than a "
                   "generic conic solver, same portfolios.")
    with c4.container(border=True):
        st.markdown("**📈 Live**")
        try:
            v = pd.read_csv(common.RECORDS / "virtual_values.csv")
            last = v.iloc[-1]
            st.metric("robust portfolio, virtual $10,000", f"${last['Robust mean-variance']:,.0f}",
                      f"{last['Robust mean-variance'] / 10_000 - 1:+.2%} since 14 Oct 2026")
            st.caption(f"Updated every weekday by a GitHub robot; latest close {last['date']}.")
        except (FileNotFoundError, KeyError):
            st.caption("Live records not found.")

    st.subheader("One idea behind everything")
    st.markdown(
        "Every model here asks the same question: **if the data is not quite right, which nearby world hurts "
        "most?** \"Nearby\" is measured by relative entropy (KL divergence), and the answer is always an "
        "*exponential tilt* of the data: weight each scenario by $e^{\\text{loss}/\\lambda}$.")
    a, b, c = st.columns(3)
    a.markdown("**EVaR and model risk.** The worst average loss over a KL ball is the entropic value-at-risk; "
               "the worst VaR or ES over a small ball is the model risk of a short data window.")
    b.markdown("**Rare credit losses.** Tilting the default probabilities makes a once-in-10,000-years loss "
               "typical, then reweighting corrects for it: Cramér's change of measure.")
    c.markdown("**Robust portfolios.** The portfolio that minimises the tilted worst case; a Parisi-type dual "
               "from spin-glass theory computes it exactly in milliseconds.")
    with st.expander("The formula"):
        st.latex(r"\sup_{\nu:\ \mathrm{KL}(\nu\,\|\,\mu)\le\rho}\ \mathbb{E}_\nu[\ell]"
                 r"\;=\;\inf_{\lambda>0}\ \Big\{\lambda\log\mathbb{E}_\mu\big[e^{\ell/\lambda}\big]+\lambda\rho\Big\},"
                 r"\qquad \nu^*(d\omega)\propto e^{\ell(\omega)/\lambda^*}\,\mu(d\omega)")
        st.markdown("With a non-linear risk such as mean–variance, the sup becomes an inf over two numbers "
                    "$(q, m)$, the Parisi-type formula of Kistler, Schmidt and Sebastiani (J. Phys. A 56, 2023).")

    st.divider()
    st.caption(f"Open source: [{common.REPO.split('github.com/')[1]}]({common.REPO}) · Educational project, "
               "not investment advice · Data: PyPortfolioOpt test prices (MIT), Yahoo Finance for the live run.")
