"""Market risk page: daily VaR / ES / EVaR with a model-risk bound, and the backtests risk teams use."""
from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from evaria.backtest import FULL_HISTORY
from evaria.risk import WINDOW, backtest_report, es, evar, rho_confidence, robust_es, robust_var, rolling_risk, var

from . import common

RHO_STEPS = [0.0, 0.1, 0.25, 0.5, 1.0, 2.0]


@st.cache_data(show_spinner=False)
def precomputed(kind: str) -> pd.DataFrame:
    return pd.read_csv(common.RESULTS / "risk" / f"forecasts_{kind}.csv.gz", index_col=0, parse_dates=True)


@st.cache_data(show_spinner=False, max_entries=16)
def forecasts(tickers: tuple, start: int, end: int, rho_mult: float) -> dict:
    """Daily forecasts for the chosen portfolio and years (instant for the default, else computed)."""
    years = slice(f"{start}-01-01", f"{end}-12-31")
    if set(tickers) == set(FULL_HISTORY) and rho_mult == 1.0:
        return {k: precomputed(k).loc[years] for k in ("historical", "filtered")}
    loss = common.portfolio_losses(tickers)
    i0 = max(loss.index.searchsorted(pd.Timestamp(f"{start}-01-01")) - WINDOW, 0)
    i1 = loss.index.searchsorted(pd.Timestamp(f"{end}-12-31"), side="right")
    sub = loss.iloc[i0:i1]
    rho = rho_mult * rho_confidence(WINDOW)
    return {"historical": rolling_risk(sub, WINDOW, rho).loc[years],
            "filtered": rolling_risk(sub, WINDOW, rho, filtered=True).loc[years]}


def render() -> None:
    common.header("Market risk with model risk",
                  "Value-at-risk and expected shortfall for the next day, how wrong they could be given one year "
                  "of data, and whether they kept their promise.")

    with st.container(border=True):
        c1, c2, c3 = st.columns([2.2, 1.6, 1.2])
        tickers = c1.multiselect("Portfolio (equal weights)", FULL_HISTORY, default=FULL_HISTORY,
                                 help="Ten large US stocks with a full price history, 1990-2018.")
        start, end = c2.slider("Years to forecast and backtest", 1991, 2018, (2006, 2010),
                               help="Each forecast uses only the 250 trading days before it.")
        rho_mult = c3.select_slider("Distrust of the data (ρ)", RHO_STEPS, value=1.0,
                                    format_func=lambda m: "none" if m == 0 else f"{m:g}× the 95% radius",
                                    help="Radius of the KL ball for the model-risk (robust) measures. 1× makes the "
                                         "ball a 95% confidence region for a tail probability estimated from 250 days.")
    if not tickers:
        st.info("Pick at least one stock.")
        return
    if end - start < 1:
        st.info("Choose at least two years, so that the 250-day backtest windows fit.")
        return

    default = set(tickers) == set(FULL_HISTORY) and rho_mult == 1.0
    with st.spinner("Computing a forecast for every day…" if not default else "Loading…"):
        fc = forecasts(tuple(sorted(tickers)), start, end, rho_mult)
    hist, filt = fc["historical"], fc["filtered"]

    # 1. Tomorrow ----------------------------------------------------------------------------------------
    st.subheader(f"Risk for the day after {hist.index[-1]:%d %b %Y}")
    loss = common.portfolio_losses(tickers)
    W = loss.loc[:hist.index[-1]].iloc[-WINDOW:].to_numpy()
    rho = rho_mult * rho_confidence(WINDOW)
    cols = st.columns(5)
    cols[0].metric("VaR 99%", common.pct(var(W, 0.99) / 100), help="Historical: the loss exceeded on 1% of days.")
    cols[1].metric("robust VaR 99%", common.pct(robust_var(W, 0.99, rho) / 100),
                   f"+{robust_var(W, 0.99, rho) - var(W, 0.99):.2f} pts model risk", delta_color="off")
    cols[2].metric("ES 97.5%", common.pct(es(W, 0.975) / 100), help="Average loss on the worst 2.5% of days (Basel).")
    cols[3].metric("robust ES 97.5%", common.pct(robust_es(W, 0.975, rho) / 100),
                   f"+{robust_es(W, 0.975, rho) - es(W, 0.975):.2f} pts model risk", delta_color="off")
    cols[4].metric("EVaR 97.5%", common.pct(evar(W, 0.975) / 100),
                   help="Worst average loss over a KL ball of radius log(1/0.025): an upper bound on ES.")
    common.note("Losses in % of portfolio value, from the 250 days up to that date. The model-risk add-on is the gap "
                "between the estimate and the worst distribution within the KL ball.")

    # 2. Chart -------------------------------------------------------------------------------------------
    st.subheader("Forecast made the day before, against what happened")
    d = pd.DataFrame({"date": hist.index, "loss": hist["loss"].clip(lower=0),
                      "VaR 99%, historical": hist["VaR 99%"], "VaR 99%, filtered": filt["VaR 99%"],
                      "VaR 99%, filtered + robust": filt["robust VaR 99%"]})
    lines = d.melt(id_vars="date", value_vars=list(d.columns[2:]), var_name="forecast", value_name="value")
    color = alt.Scale(domain=list(d.columns[2:]), range=[common.SLATE, common.GARNET, "#e79aac"])
    bars = alt.Chart(d).mark_bar(color="#c9cfd8", width=1.2).encode(
        x=alt.X("date:T", title=None), y=alt.Y("loss:Q", title="daily loss, % of value"))
    exc = alt.Chart(d[d["loss"] > d["VaR 99%, historical"]]).mark_point(color=common.INK, size=18, filled=True).encode(
        x="date:T", y="loss:Q", tooltip=[alt.Tooltip("date:T"), alt.Tooltip("loss:Q", format=".2f")])
    ln = alt.Chart(lines).mark_line(strokeWidth=1.6).encode(
        x="date:T", y="value:Q", color=alt.Color("forecast:N", scale=color, legend=alt.Legend(orient="top", title=None)))
    st.altair_chart((bars + ln + exc).properties(height=360), use_container_width=True)
    common.note("Grey bars: daily losses. Dots: days the historical VaR 99% was exceeded. The historical forecast "
                "moves in steps and lags; the filtered one rescales the past by today's volatility (EWMA, λ = 0.94).")

    # 3. Backtests ---------------------------------------------------------------------------------------
    st.subheader("Did each forecast keep its promise?")
    rows = []
    for name, frame in (("historical", hist), ("filtered", filt)):
        rep = backtest_report(frame)
        for col, label in (("VaR 99%", ""), ("robust VaR 99%", " + robust")):
            r = rep.loc[col]
            rows.append({"method": name + label, "exceptions": int(r["exceptions"]),
                         "expected": round(float(r["expected"]), 1),
                         "Kupiec p (rate)": round(float(r["Kupiec p"]), 3),
                         "Christoffersen p (rate + clustering)": round(float(r["Christoffersen p (cc)"]), 3),
                         "Basel traffic light": common.traffic_light(r["windows red"], r["windows green"]),
                         "ES 97.5%: Z2": round(float(rep.loc[("ES 97.5%" if not label else "robust ES 97.5%"),
                                                             "Acerbi-Szekely Z2"]), 2)})
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    common.note("Kupiec: is the exception rate 1%? Christoffersen: right rate and no clustering. p < 0.05 rejects "
                "the forecast. Traffic light: exceptions per 250 days, red at 10 or more. Z2 (Acerbi–Székely) is "
                "about 0 when ES is right, positive when too low, negative when too high.")

    with st.expander("How the measures are computed"):
        st.markdown(
            "- **Historical simulation**: tomorrow's loss distribution is the last 250 days of losses.\n"
            "- **Filtered**: each past loss is divided by the EWMA volatility of its day and multiplied by today's.\n"
            "- **Robust (model risk)**: the worst VaR or ES over all distributions within a KL ball of the data. "
            "Robust VaR solves a Bernoulli equation; robust ES swaps sup and min (Sion) and uses the same "
            "one-dimensional dual as EVaR. Both exact, no simulation.\n"
            "- Limit: no distribution in the ball puts weight beyond the worst loss of the window.")
        st.markdown(f"Code: [`src/evaria/risk.py`]({common.REPO}/blob/main/src/evaria/risk.py) · full 28-year "
                    f"report: [`results/risk/summary.md`]({common.REPO}/blob/main/results/risk/summary.md)")
