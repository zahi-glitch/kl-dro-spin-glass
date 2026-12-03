"""Live page: the virtual $10,000, the daily risk monitor, and SQL analytics on the robot's records."""
from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from evaria import analytics

from . import common


@st.cache_data(ttl=3600, show_spinner=False)
def records():
    values = pd.read_csv(common.RECORDS / "virtual_values.csv", parse_dates=["date"])
    risk = pd.read_csv(common.RECORDS / "risk_forecasts.csv") if (common.RECORDS / "risk_forecasts.csv").exists() else None
    return values, risk


@st.cache_data(ttl=3600, show_spinner=False)
def sql_results():
    con = analytics.build(common.RECORDS)
    have = analytics.tables(con)
    out = []
    for file, title, question, needs in analytics.QUERIES:
        if needs <= have:
            out.append((file, title, question, analytics.query(con, file, common.SQL),
                        (common.SQL / file).read_text()))
    return out


def render() -> None:
    common.header("Live: a virtual $10,000",
                  "Invested at the close of 14 October 2026 in each strategy and two benchmarks, on nine ETFs. "
                  "A GitHub Actions robot updates everything after every US trading day.")
    try:
        values, risk = records()
    except FileNotFoundError:
        st.info("The live records are not in this copy of the repository.")
        return

    long = values.melt(id_vars="date", var_name="strategy", value_name="value")
    names = list(values.columns[1:])
    chart = alt.Chart(long).mark_line(strokeWidth=2).encode(
        x=alt.X("date:T", title=None), y=alt.Y("value:Q", scale=alt.Scale(zero=False), title="value, $"),
        color=alt.Color("strategy:N", scale=alt.Scale(domain=names, range=[common.STRATEGY_COLORS.get(n, common.SLATE)
                                                                            for n in names]),
                        legend=alt.Legend(orient="top", title=None, columns=3, labelLimit=320)),
        strokeDash=alt.condition(alt.FieldOneOfPredicate("strategy", [n for n in names if n.startswith("Benchmark")]),
                                 alt.value([4, 3]), alt.value([1, 0])),
        tooltip=[alt.Tooltip("date:T"), "strategy", alt.Tooltip("value:Q", format="$,.2f")])
    rule = alt.Chart(pd.DataFrame({"y": [10_000]})).mark_rule(color=common.MIST, strokeDash=[2, 2]).encode(y="y:Q")
    st.altair_chart((chart + rule).properties(height=340), use_container_width=True)

    last = values.iloc[-1]
    cols = st.columns(len(names))
    for c, n in zip(cols, names):
        c.metric(n.replace("Benchmark: ", ""), f"${last[n]:,.0f}", f"{last[n] / 10_000 - 1:+.2%}")
    common.note(f"Latest close {last['date']:%d %b %Y}. Monthly rebalancing with no look-ahead and 10 bps costs.")

    if risk is not None:
        st.subheader("Risk monitor: the next trading day")
        latest = risk[risk["loss"].isna()].set_index("strategy")
        done = risk.dropna(subset=["loss"])
        rows = []
        for n, r in latest.iterrows():
            d = done[done["strategy"] == n]
            rows.append({"strategy": n, "VaR 99%": f"{r['var99_filtered']:.2f}%", "ES 97.5%": f"{r['es975_filtered']:.2f}%",
                         "robust ES 97.5%": f"{r['robust_es975_filtered']:.2f}%",
                         "VaR exceeded so far": f"{int((d['loss'] > d['var99_filtered']).sum())} of {len(d)} days "
                                                f"(expected {0.01 * len(d):.1f})"})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        common.note("From each portfolio's current holdings and the last 250 days, rescaled by today's volatility; "
                    "every forecast is stored with the loss that followed, so the backtest builds up live.")

    st.subheader("Analytics in SQL")
    st.markdown("The robot's records are loaded into SQLite; each question below is one query in "
                f"[`sql/`]({common.REPO}/tree/main/sql), tested against pandas.")
    for file, title, question, df, sql in sql_results():
        with st.container(border=True):
            st.markdown(f"**{title}** · *{question}*")
            if file == "monthly_returns.sql":
                df = df.pivot(index="strategy", columns="month", values="return_pct").reset_index()
            st.dataframe(df, hide_index=True, use_container_width=True)
            with st.expander(f"SQL: {file}"):
                st.code(sql, language="sql")
