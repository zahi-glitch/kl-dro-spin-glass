"""Overview page: the problem in one example, the method, and the main results."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from evaria.risk import rho_confidence, robust_var, var

from . import common


@st.cache_data(show_spinner=False)
def example():
    """The worked example: the 250 days up to the end of 2007, equal-weight portfolio of the ten stocks."""
    loss = common.portfolio_losses(common.stock_returns().columns)
    w = loss.loc[:"2007-12-31"].iloc[-250:].to_numpy()
    worst = sorted(w, reverse=True)[:3]
    return worst, var(w, 0.99), robust_var(w, 0.99, rho_confidence(250))


def render() -> None:
    st.title("Market and credit risk with model-risk bounds")
    st.markdown(f"<p style='font-size:1.15rem;color:{common.SLATE};margin-top:-0.6rem'>Risk estimates with a "
                "measured margin for model error.</p>", unsafe_allow_html=True)

    worst, hist, robust = example()
    st.subheader("The problem, in one example")
    left, right = st.columns([1.25, 1])
    left.markdown(
        "A risk manager estimates tomorrow's **value-at-risk (VaR)**: the loss that should be exceeded on only 1% "
        "of days. The standard method takes the last 250 trading days and reads off the 1% tail.\n\n"
        "For an equal-weight portfolio of ten large US stocks at the end of 2007, that tail is just the three "
        "worst days of the year, so the estimate rests on two or three observations. **How much could it be wrong, "
        "given that so little data supports it?**")
    right.dataframe(pd.DataFrame({
        "": ["worst day of 2007", "second-worst day", "third-worst day", "historical VaR 99%",
             "worst case (95% confidence)"],
        "daily loss": [f"{worst[0]:.2f}%", f"{worst[1]:.2f}%", f"{worst[2]:.2f}%", f"{hist:.2f}%", f"{robust:.2f}%"]}),
        hide_index=True, use_container_width=True)

    st.subheader("The method")
    a, b, c = st.columns(3)
    a.markdown("**1. Start from the data.**  \nEach of the last 250 days counts equally.")
    b.markdown("**2. Allow the data to be somewhat wrong.**  \nConsider every reweighting of those days that is "
               "still statistically consistent with what was observed, within one budget.")
    c.markdown("**3. Report the worst case.**  \nThe worst reweighting gives more weight to the bad days. It is "
               "computed exactly, in milliseconds.")
    st.info(f"In the example the worst case is **{robust:.2f}%** instead of {hist:.2f}%. The difference, "
            f"{robust - hist:.2f} percentage points, is the **model-risk margin**: risk that comes from having "
            "little data, not from the market. It does not predict crises: in 2008 the market changed regime, which "
            "is handled separately by rescaling the past to today's volatility (see *Market risk*).")

    st.subheader("Results")
    risk, credit, bt = common.load_json("risk/results.json"), common.load_json("credit/results.json"), \
        common.load_json("backtest/results.json")
    hist_bt = risk["report"]["historical"]["VaR 99%"]
    rob = bt["metrics"]["Robust mean-variance (KSS23 dual)"]
    speed = bt["speed"]
    c1, c2, c3, c4 = st.columns(4)
    with c1.container(border=True):
        st.markdown("**Market risk**")
        st.metric("standard VaR 99% exceeded", f"{int(hist_bt['exceptions'])} times",
                  f"{round(hist_bt['expected'])} expected, 1991–2018", delta_color="off")
        st.caption("Volatility filtering fixes the timing; the model-risk bound fixes the level.")
    with c2.container(border=True):
        st.markdown("**Credit risk**")
        st.metric("variance reduction", f"{credit['rare']['variance_reduction']:,.0f}×")
        st.caption("For losses seen once in 10,000 years: importance sampling against plain simulation, "
                   "500-loan book.")
    with c3.container(border=True):
        st.markdown("**Portfolios**")
        st.metric("Sharpe ratio over 26 years", f"{rob['Sharpe (rf = 0)']:.2f}", "0.94 for minimum variance",
                  delta_color="off")
        st.caption(f"A small gain; the exact computation is {speed['backtest_conic_s'] / speed['backtest_dual_s']:.0f}× "
                   "faster than a generic solver.")
    with c4.container(border=True):
        st.markdown("**Live**")
        try:
            v = pd.read_csv(common.RECORDS / "virtual_values.csv")
            last = v.iloc[-1]
            st.metric("robust portfolio, from $10,000", f"${last['Robust mean-variance']:,.0f}",
                      f"{last['Robust mean-variance'] / 10_000 - 1:+.2%} since 14 Oct 2026", delta_color="off")
            st.caption(f"Updated every trading day; latest close {last['date']}.")
        except (FileNotFoundError, KeyError):
            st.caption("Live records not found.")

    with st.expander("The mathematics, for the curious"):
        st.markdown("The budget limits the relative entropy (Kullback–Leibler divergence) between the reweighted "
                    "days ν and the data μ. The worst average loss has an exact one-dimensional formula, and the "
                    "worst reweighting is an exponential tilt of the data:")
        st.latex(r"\sup_{\nu:\ \mathrm{KL}(\nu\,\|\,\mu)\le\rho}\ \mathbb{E}_\nu[\ell]"
                 r"\;=\;\inf_{\lambda>0}\ \Big\{\lambda\log\mathbb{E}_\mu\big[e^{\ell/\lambda}\big]+\lambda\rho\Big\},"
                 r"\qquad \nu^*(d\omega)\propto e^{\ell(\omega)/\lambda^*}\,\mu(d\omega)")
        st.markdown("For the mean–variance risk of the portfolio page the formula has two parameters, a "
                    "Parisi-type formula from spin-glass theory (Kistler, Schmidt and Sebastiani, J. Phys. A 56, 2023).")

    st.divider()
    st.caption(f"Code: [{common.REPO.split('github.com/')[1]}]({common.REPO}) · Educational project, not investment "
               "advice · Data: PyPortfolioOpt test prices (MIT licence), Yahoo Finance for the live portfolio.")
