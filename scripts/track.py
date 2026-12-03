"""Automatic tracking (run every weekday by .github/workflows/paper-trading.yml, or by hand).

    python scripts/track.py

1. The virtual $10,000: starts it at the latest close if it does not exist yet, then writes its value day by
   day to paper_trading/virtual_values.csv and a short summary to paper_trading/virtual_report.md.
2. The records behind it: closing prices since the start (fund_prices.csv), the holdings of each portfolio at each
   close (virtual_weights.csv), and the daily risk monitor (risk_forecasts.csv): each portfolio's VaR and
   Expected Shortfall for the next day, with the loss that followed.
3. The analytics report: SQL queries (sql/*.sql) on those records, written to paper_trading/analytics.md.
4. The monthly paper-trading log: on the first run of each calendar month, appends today's weights of the four
   strategies to paper_trading/log.csv.

Educational tool, not investment advice.
"""
from __future__ import annotations

import csv
from datetime import date

from tapdual import analytics, live

VALUES = live.VIRTUAL.with_name("virtual_values.csv")
REPORT = live.VIRTUAL.with_name("virtual_report.md")
PRICES = live.VIRTUAL.with_name("fund_prices.csv")
WEIGHTS = live.VIRTUAL.with_name("virtual_weights.csv")
RISK = live.VIRTUAL.with_name("risk_forecasts.csv")
ANALYTICS = live.VIRTUAL.with_name("analytics.md")


def write_records(prices, v):
    """Prices since the start, holdings at each close, and the risk monitor; returns the risk table."""
    since = prices.loc[str(v.start):]
    since.round(4).rename_axis("date").reset_index().melt(id_vars="date", var_name="ticker", value_name="close") \
        .assign(date=lambda d: d["date"].dt.date.astype(str)).to_csv(PRICES, index=False)
    with WEIGHTS.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "strategy", "ticker", "weight"])
        for name, W in v.weights_path.items():
            for d, row in zip(v.dates, W):
                for t, x in zip(v.tickers, row):
                    w.writerow([d.isoformat(), name, t, f"{x:.6f}"])
    risk = live.risk_monitor(prices, v)
    risk.round(4).to_csv(RISK, index=False)
    return risk


def risk_section(risk) -> str:
    latest = risk[risk["loss"].isna()].set_index("strategy")
    done = risk.dropna(subset=["loss"])
    rows = []
    for name, r in latest.iterrows():
        d = done[done["strategy"] == name]
        exc = int((d["loss"] > d["var99_filtered"]).sum())
        rows.append(f"| {name} | {r['var99_filtered']:.2f}% | {r['es975_filtered']:.2f}% | "
                    f"{r['robust_es975_filtered']:.2f}% | {exc} of {len(d)} days (expected {0.01 * len(d):.1f}) |")
    return ("## Risk monitor: the next trading day\n\n"
            "From each portfolio's current holdings and the last 250 days, rescaled by today's volatility "
            "(filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).\n\n"
            "| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |\n|---|---|---|---|---|\n"
            + "\n".join(rows) + "\n\nAll history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.\n")


def logged_this_month(today: date) -> bool:
    if not live.LOG.exists():
        return False
    with live.LOG.open() as f:
        return any(r["run_date"][:7] == today.isoformat()[:7] for r in csv.DictReader(f))


def main():
    saved = live.load_virtual()
    tickers = saved[2] if saved else list(live.UNIVERSE)
    prices = live.get_prices(tickers, years=live.years_needed(saved[0]) if saved else 3)
    if saved is None:
        start, capital = live.start_virtual(prices)
        print(f"Started a virtual ${capital:,.0f} at the close of {start}.")
    else:
        start, capital = saved[:2]

    v = live.simulate(prices, start, capital)
    names = list(v.values)
    VALUES.parent.mkdir(parents=True, exist_ok=True)
    with VALUES.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", *names])
        for i, d in enumerate(v.dates):
            w.writerow([d.isoformat(), *[f"{v.values[n][i]:.2f}" for n in names]])

    risk = write_records(prices, v)
    rows = "\n".join(f"| {n} | ${v.values[n][-1]:,.2f} | {v.values[n][-1] - capital:+,.2f} | "
                     f"{100 * (v.values[n][-1] / capital - 1):+.2f}% |" for n in names)
    REPORT.write_text(
        f"# Virtual ${capital:,.0f}\n\n"
        f"Invested at the close of {start}; latest prices {v.dates[-1]} ({len(v.dates) - 1} trading days, "
        f"{v.rebalances} monthly rebalances). Educational, no real money.\n\n"
        f"| strategy | worth now | gain ($) | gain (%) |\n|---|---|---|---|\n{rows}\n\n"
        f"Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.\n\n"
        + risk_section(risk))
    print(REPORT.read_text())
    ANALYTICS.write_text(analytics.report(live.VIRTUAL.parent))

    today = date.today()
    if not logged_this_month(today):
        for m in live.append_log(live.compute(live.get_prices(list(live.UNIVERSE)))):
            print(m)
    else:
        print("Monthly log: already saved this month.")


if __name__ == "__main__":
    main()
