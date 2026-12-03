"""SQL analytics over the paper-trading records.

The robot keeps its records as CSV files in paper_trading/ (the source of truth, easy to diff in git).
`build` loads them into an SQLite database with one table per record, in long ("tidy") format:

    run(start, capital)                                  the virtual investment
    portfolio_values(date, strategy, value)              value of each portfolio at each close
    weights(date, strategy, ticker, weight)              holdings of each portfolio at each close
    prices(date, ticker, close)                          closing prices since the start
    risk_forecasts(as_of, for_date, strategy, var99, var99_filtered, es975_filtered,
                   robust_es975_filtered, loss)          the daily risk monitor

and the queries in sql/*.sql answer the questions of the analytics report (paper_trading/analytics.md).
Queries whose tables are not there yet are skipped.
"""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "sql"
RECORDS = ROOT / "paper_trading"

# (file, title, question it answers, tables it needs)
QUERIES = [
    ("performance.sql", "Performance since the start",
     "How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?",
     {"portfolio_values", "run"}),
    ("vs_market.sql", "Behaviour against the US stock market",
     "On the market's bad days, how much of the fall does each portfolio take on, and on its good days, "
     "how much of the rise?", {"portfolio_values"}),
    ("monthly_returns.sql", "Monthly returns (%)", "Month by month, which portfolio did better?",
     {"portfolio_values", "run"}),
    ("concentration.sql", "Concentration today",
     "How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)",
     {"weights"}),
    ("fund_moves.sql", "What moved", "Which funds drove the results this week and since the start?",
     {"prices", "run"}),
    ("risk_exceptions.sql", "Risk forecasts against reality",
     "How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?", {"risk_forecasts"}),
]


def build(records: Path = RECORDS) -> sqlite3.Connection:
    """An in-memory SQLite database with the records found in `records`."""
    con = sqlite3.connect(":memory:")
    con.create_function("SQRT", 1, lambda x: math.sqrt(x) if x is not None and x >= 0 else None)
    state = records / "virtual_portfolio.json"
    if state.exists():
        d = json.loads(state.read_text())
        pd.DataFrame([{"start": d["start"], "capital": float(d["capital"])}]).to_sql("run", con, index=False)
    values = records / "virtual_values.csv"
    if values.exists():
        df = pd.read_csv(values).melt(id_vars="date", var_name="strategy", value_name="value")
        df.to_sql("portfolio_values", con, index=False)
    for name, table in [("virtual_weights.csv", "weights"), ("fund_prices.csv", "prices"),
                        ("risk_forecasts.csv", "risk_forecasts")]:
        if (records / name).exists():
            pd.read_csv(records / name).to_sql(table, con, index=False)
    return con


def tables(con) -> set:
    return {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def query(con, file: str, sql_dir: Path = SQL) -> pd.DataFrame:
    return pd.read_sql_query((Path(sql_dir) / file).read_text(), con)


def _md_table(df: pd.DataFrame) -> str:
    def cell(v):
        if isinstance(v, float):
            return "" if math.isnan(v) else f"{v:g}"
        return str(v)
    head = "| " + " | ".join(str(c).replace("_", " ") for c in df.columns) + " |"
    rule = "|" + "---|" * len(df.columns)
    body = ["| " + " | ".join(cell(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([head, rule, *body])


def report(records: Path = RECORDS) -> str:
    """The analytics report in Markdown: one section per query, with a link to its SQL."""
    con = build(records)
    have = tables(con)
    parts = ["# Analytics", "",
             "Questions about the virtual portfolios, answered in SQL on the robot's records "
             "(`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). "
             "Updated automatically on weekdays. Educational, no real money.", ""]
    for file, title, question, needs in QUERIES:
        if not needs <= have:
            continue
        df = query(con, file)
        if file == "monthly_returns.sql":
            df = df.pivot(index="strategy", columns="month", values="return_pct").reset_index()
            df.columns.name = None
        parts += [f"## {title}", "", f"*{question}* ([`{file}`](../sql/{file}))", "", _md_table(df), ""]
    return "\n".join(parts)
