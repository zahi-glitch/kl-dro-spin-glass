"""Build the EVaRia landing dashboard for GitHub Pages: one static page, data embedded, charts in Vega-Lite.

Reads the committed results (results/) and the robot's records (paper_trading/), so it needs only pandas.
Run by .github/workflows/pages.yml after every robot update; locally:

    python scripts/build_site.py            # writes site/index.html
    EVARIA_APP_URL=https://... python scripts/build_site.py   # with a link to the interactive app
"""
from __future__ import annotations

import html
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS, RECORDS, OUT = ROOT / "results", ROOT / "paper_trading", ROOT / "site"
REPO = "https://github.com/zahi-glitch/kl-dro-spin-glass"
APP_URL = os.environ.get("EVARIA_APP_URL") or "https://kl-dro-spin-glass-cnf69lfxrvsd4wqpvzymvm.streamlit.app"   # the Streamlit app
INK, GARNET, MIST, SLATE, TEAL, GOLD = "#1d2a44", "#c0395a", "#9aa4b1", "#5b6b85", "#2f7f86", "#c4932f"
COLORS = {"Equal weight": MIST, "Markowitz": GOLD, "Minimum variance": TEAL, "Robust mean-variance": GARNET,
          "Benchmark: US stocks (SPY)": INK, "Benchmark: 60/40 stocks/bonds": SLATE}
VEGA = ['https://cdn.jsdelivr.net/npm/vega@5.30.0', 'https://cdn.jsdelivr.net/npm/vega-lite@5.21.0',
        'https://cdn.jsdelivr.net/npm/vega-embed@6.26.0']


def pct(v, d=2):
    return f"{100 * v:.{d}f}%"


def table(rows, header) -> str:
    th = "".join(f"<th>{html.escape(h)}</th>" for h in header)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def live_chart(values: pd.DataFrame) -> dict:
    long = values.melt(id_vars="date", var_name="strategy", value_name="value")
    names = list(values.columns[1:])
    return {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json", "width": "container", "height": 300,
        "data": {"values": long.to_dict(orient="records")},
        "layer": [
            {"mark": {"type": "rule", "color": MIST, "strokeDash": [2, 2]}, "encoding": {"y": {"datum": 10000}}},
            {"mark": {"type": "line", "strokeWidth": 2},
             "encoding": {"x": {"field": "date", "type": "temporal", "title": None},
                          "y": {"field": "value", "type": "quantitative", "scale": {"zero": False}, "title": "value, $"},
                          "color": {"field": "strategy", "type": "nominal", "title": None,
                                    "scale": {"domain": names, "range": [COLORS.get(n, SLATE) for n in names]},
                                    "legend": {"orient": "top", "columns": 3, "labelLimit": 320}},
                          "strokeDash": {"condition": {"test": "indexof(datum.strategy, 'Benchmark') == 0",
                                                       "value": [4, 3]}, "value": [1, 0]},
                          "tooltip": [{"field": "date", "type": "temporal"}, {"field": "strategy"},
                                      {"field": "value", "format": "$,.2f"}]}}]}


def crisis_chart() -> dict:
    h = pd.read_csv(RESULTS / "risk" / "forecasts_historical.csv.gz", index_col=0, parse_dates=True)
    f = pd.read_csv(RESULTS / "risk" / "forecasts_filtered.csv.gz", index_col=0, parse_dates=True)
    sl = slice("2007-06-01", "2009-12-31")
    d = pd.DataFrame({"date": h.loc[sl].index.strftime("%Y-%m-%d"), "loss": h.loc[sl, "loss"].clip(lower=0).round(3),
                      "historical": h.loc[sl, "VaR 99%"].round(3), "filtered": f.loc[sl, "VaR 99%"].round(3)})
    d["exception"] = d["loss"] > d["historical"]
    return {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json", "width": "container", "height": 300,
        "data": {"values": d.to_dict(orient="records")},
        "layer": [
            {"mark": {"type": "bar", "color": "#8f9aab", "opacity": 0.5},
             "encoding": {"x": {"field": "date", "type": "temporal", "title": None},
                          "y": {"field": "loss", "type": "quantitative", "title": "daily loss, % of value"}}},
            {"transform": [{"fold": ["historical", "filtered"], "as": ["VaR 99%", "v"]}],
             "mark": {"type": "line", "strokeWidth": 1.8},
             "encoding": {"x": {"field": "date", "type": "temporal"}, "y": {"field": "v", "type": "quantitative"},
                          "color": {"field": "VaR 99%", "type": "nominal", "title": "VaR 99%",
                                    "scale": {"domain": ["historical", "filtered"], "range": [SLATE, GARNET]},
                                    "legend": {"orient": "top"}}}},
            {"transform": [{"filter": "datum.exception"}], "mark": {"type": "point", "filled": True, "size": 22,
                                                                     "color": GOLD},
             "encoding": {"x": {"field": "date", "type": "temporal"}, "y": {"field": "loss", "type": "quantitative"},
                          "tooltip": [{"field": "date", "type": "temporal"}, {"field": "loss", "format": ".2f"}]}}]}


def rare_chart(rare: dict) -> dict:
    rows = [{"scenarios": n, "method": m, "error": 100 * e}
            for m, key in (("plain Monte Carlo", "plain_rel_error"), ("importance sampling", "is_rel_error"))
            for n, e in zip(rare["n"], rare[key])]
    return {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json", "width": "container", "height": 260,
        "data": {"values": rows}, "mark": {"type": "line", "point": True, "strokeWidth": 2},
        "encoding": {"x": {"field": "scenarios", "type": "quantitative", "scale": {"type": "log"}},
                     "y": {"field": "error", "type": "quantitative", "scale": {"type": "log"},
                           "title": "relative error, %"},
                     "color": {"field": "method", "type": "nominal", "title": None,
                               "scale": {"domain": ["plain Monte Carlo", "importance sampling"], "range": [MIST, GARNET]},
                               "legend": {"orient": "top"}}}}


def build() -> str:
    risk = json.loads((RESULTS / "risk" / "results.json").read_text())
    credit = json.loads((RESULTS / "credit" / "results.json").read_text())
    bt = json.loads((RESULTS / "backtest" / "results.json").read_text())
    values = pd.read_csv(RECORDS / "virtual_values.csv")
    last = values.iloc[-1]
    names = list(values.columns[1:])
    logo = (ROOT / "assets" / "evaria-logo.svg").read_text()
    logo_dark = (ROOT / "assets" / "evaria-logo-dark.svg").read_text()
    hist = risk["report"]["historical"]["VaR 99%"]
    robm = bt["metrics"]["Robust mean-variance (KSS23 dual)"]
    sp = bt["speed"]

    cards = [
        ("Market risk", f"{int(hist['exceptions'])}×", f"historical VaR 99% exceeded, {hist['expected']:.0f} promised (1991–2018)"),
        ("Credit risk", f"{credit['rare']['variance_reduction']:,.0f}×",
         "variance reduction for a 1-in-10,000 loss, by exponential tilting"),
        ("Robust portfolio", f"{robm['Sharpe (rf = 0)']:.2f}",
         f"Sharpe ratio over 26 years; exact dual {sp['backtest_conic_s'] / sp['backtest_dual_s']:.0f}× faster"),
        ("Live", f"${last['Robust mean-variance']:,.0f}",
         f"robust portfolio from a virtual $10,000, {last['Robust mean-variance'] / 1e4 - 1:+.2%} since 14 Oct 2026"),
    ]
    card_html = "".join(f'<div class="card"><div class="k">{k}</div><div class="v">{v}</div><div class="d">{d}</div></div>'
                        for k, v, d in cards)

    live_rows = [[n.replace("Benchmark: ", ""), f"${last[n]:,.2f}", f"{last[n] / 1e4 - 1:+.2%}"] for n in names]
    monitor = ""
    if (RECORDS / "risk_forecasts.csv").exists():
        rf = pd.read_csv(RECORDS / "risk_forecasts.csv")
        latest, done = rf[rf["loss"].isna()].set_index("strategy"), rf.dropna(subset=["loss"])
        mrows = []
        for n, r in latest.iterrows():
            d = done[done["strategy"] == n]
            mrows.append([n.replace("Benchmark: ", ""), f"{r['var99_filtered']:.2f}%", f"{r['es975_filtered']:.2f}%",
                          f"{r['robust_es975_filtered']:.2f}%",
                          f"{int((d['loss'] > d['var99_filtered']).sum())} of {len(d)} (expected {0.01 * len(d):.1f})"])
        monitor = ("<h3>Risk monitor: the next trading day</h3>"
                   + table(mrows, ["portfolio", "VaR 99%", "ES 97.5%", "robust ES 97.5%", "VaR exceeded so far"]))

    vrows = []
    for key, label in (("historical", "historical"), ("filtered", "filtered by EWMA volatility")):
        for col, suffix in (("VaR 99%", ""), ("robust VaR 99%", " + model risk (KL)")):
            r = risk["report"][key][col]
            vrows.append([label + suffix, int(r["exceptions"]), f"{r['expected']:.0f}",
                          "&lt; 0.001" if r["Kupiec p"] < 0.001 else f"{r['Kupiec p']:.3f}",
                          f"{100 * r['windows red']:.0f}%"])
    irb = credit["irb"]
    irows = [[pct(r["pd"]), pct(r["rho"], 1), pct(r["K_formula"]), pct(r["UL_mc"])] for r in irb]
    brows = [[n, pct(m["annual return"], 1), pct(m["annual volatility"], 1), f"{m['Sharpe (rf = 0)']:.2f}",
              pct(m["max drawdown"], 1)] for n, m in bt["metrics"].items()]
    book = credit["book"]

    specs = {"live": live_chart(values), "crisis": crisis_chart(), "rare": rare_chart(credit["rare"])}
    app_button = f'<a class="btn primary" href="{APP_URL}">Open the interactive app</a>' if APP_URL else ""
    updated = datetime.now(timezone.utc).strftime("%d %b %Y")
    scripts = "".join(f'<script src="{u}"></script>' for u in VEGA)

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>EVaRia: risk under the worst plausible tilt</title>
<meta name="description" content="Tail-risk, credit-risk and robust-portfolio models with exact large-deviation methods, backtested and tracked live.">
<link rel="icon" href="evaria-mark.svg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
{scripts}
<style>
:root{{--ink:{INK};--accent:{GARNET};--muted:{SLATE};--bg:#ffffff;--panel:#f4f6fa;--line:#e3e7ee}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--ink:#e9edf5;--accent:#ef6f8c;--muted:#a7b1c2;--bg:#0f1626;--panel:#172036;--line:#26314a}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 16px}}
header{{padding:48px 0 24px}} .logo svg{{height:84px;width:auto}} .logo .dark{{display:none}}
@media (prefers-color-scheme: dark){{.logo .light{{display:none}} .logo .dark{{display:inline}}}}
h1{{font:600 1.9rem/1.25 Lora,serif;margin:18px 0 6px}} h2{{font:600 1.45rem/1.3 Lora,serif;margin:44px 0 8px}}
h3{{font-size:1.02rem;margin:24px 0 8px}} .lead{{color:var(--muted);font-size:1.08rem;max-width:760px}}
.btns{{margin:20px 0 4px;display:flex;gap:10px;flex-wrap:wrap}}
.btn{{display:inline-block;padding:9px 16px;border-radius:8px;border:1px solid var(--line);color:var(--ink);text-decoration:none;font-weight:500}}
.btn.primary{{background:var(--accent);border-color:var(--accent);color:#fff}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-top:28px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px}}
.card .k{{font-weight:600;font-size:.92rem}} .card .v{{font:600 2rem/1.2 Lora,serif;margin:6px 0;color:var(--accent)}}
.card .d{{color:var(--muted);font-size:.88rem}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:24px}}
.chart{{width:100%;margin:6px 0}} .note{{color:var(--muted);font-size:.86rem}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:.92rem;margin:4px 0}}
th,td{{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line)}} th{{color:var(--muted);font-weight:500}}
.idea{{background:var(--panel);border-left:4px solid var(--accent);padding:14px 18px;border-radius:6px}}
footer{{margin:56px 0 36px;color:var(--muted);font-size:.86rem;border-top:1px solid var(--line);padding-top:18px}}
a{{color:var(--accent)}}
</style></head><body><div class="wrap">
<header>
  <div class="logo"><span class="light">{logo}</span><span class="dark">{logo_dark}</span></div>
  <h1>Risk under the worst plausible tilt.</h1>
  <p class="lead">Tail-risk measures that know how much to distrust their own data, credit losses seen once in ten
  thousand years, and portfolios built for the bad days: computed exactly with large-deviation methods, backtested,
  and tracked live by a robot every trading day.</p>
  <div class="btns">{app_button}<a class="btn" href="{REPO}">Code on GitHub</a>
  <a class="btn" href="{REPO}/blob/main/notebooks/risk_quickstart.ipynb">Risk quickstart notebook</a></div>
  <div class="cards">{card_html}</div>
</header>

<div class="idea"><b>One idea behind everything.</b> If the data is not quite right, which nearby world hurts most?
"Nearby" is measured by relative entropy (KL divergence), and the answer is always an <i>exponential tilt</i>: weight each
scenario by e<sup>loss/λ</sup>. That one tilt gives the entropic value-at-risk (EVaR), the model risk of a short
data window, rare-event simulation for credit portfolios, and robust portfolios, the last computed exactly by a
Parisi-type dual from spin-glass theory.</div>

<h2>Live: a virtual $10,000</h2>
<p class="note">Invested at the close of 14 October 2026 in each strategy and two benchmarks, on nine ETFs; monthly
rebalancing with no look-ahead and 0.1% costs. Latest close: {last['date']}.</p>
<div id="live" class="chart"></div>
{table(live_rows, ["portfolio", "value", "since the start"])}
{monitor}
<p class="note">More questions about the run, answered in SQL: <a href="{REPO}/blob/main/paper_trading/analytics.md">analytics</a>
(<a href="{REPO}/tree/main/sql">queries</a>).</p>

<h2>Market risk with model risk</h2>
<p class="lead">Daily VaR 99% for an equal-weight portfolio of 10 US stocks, each forecast from the 250 days before it.
Historical simulation reacts late; filtering by today's volatility fixes the timing, and the model-risk bound (worst
VaR over a KL ball, a 95% confidence region for the tail) fixes the level.</p>
<div id="crisis" class="chart"></div>
<p class="note">2007–2009. Dots: days the historical VaR was exceeded.</p>
<h3>Backtest, 1991–2018 ({risk['report']['historical']['VaR 99%']['expected']:.0f} exceptions expected)</h3>
{table(vrows, ["VaR 99% method", "exceptions", "expected", "Kupiec p", "250-day windows in the Basel red zone"])}

<h2>Credit portfolio risk</h2>
<p class="lead">The Gaussian one-factor model behind Basel IRB. For a 500-loan corporate book: expected loss
{pct(book['expected_loss'])}, VaR 99.9% {pct(book['var999'])}, ES 99.9% {pct(book['es999'])}; the IRB formula gives
{pct(book['asrf999'])}, and the gap is the concentration it misses.</p>
<div class="grid2"><div><h3>Rare losses: plain Monte Carlo vs exponential tilting</h3><div id="rare" class="chart"></div>
<p class="note">Estimating P(loss &gt; {pct(credit['rare']['x'])}) ≈ {credit['rare']['p']:.1e}. The tilt is Cramér's change of
measure (Glasserman and Li, 2005); C++ simulation core.</p></div>
<div><h3>Check against the Basel IRB formula</h3>{table(irows, ["PD", "correlation", "IRB capital", "simulated (5,000 loans)"])}</div></div>

<h2>Robust portfolios, 26 years out of sample</h2>
<p class="lead">Ten US stocks, 1992–2018, monthly walk-forward, long-only, 0.1% costs. The robust portfolio minimises the
worst case over a KL ball around the last two years of returns; the Parisi-type dual computes it in milliseconds,
{sp['backtest_conic_s'] / sp['backtest_dual_s']:.0f}× faster end to end than a generic conic solver, with the same portfolios.</p>
{table(brows, ["strategy", "annual return", "volatility", "Sharpe", "max drawdown"])}
<p class="note">Limits: survivorship bias, one dataset, zero risk-free rate. A modest Sharpe gain; the edge is exactness and speed.</p>

<footer>EVaRia · open source on <a href="{REPO}">GitHub</a> · updated {updated} · educational project, not investment
advice · data: PyPortfolioOpt test prices (MIT), Yahoo Finance for the live run.<br>
Based on N. Kistler, M. A. Schmidt, G. Sebastiani, <i>On the REM approximation of TAP free energies</i>, J. Phys. A 56 (2023) 294001.</footer>
</div>
<script>
const specs = {json.dumps(specs)};
const dark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
const cfg = {{background: null, font: 'Inter', axis: {{labelColor: dark ? '#a7b1c2' : '{SLATE}', titleColor: dark ? '#a7b1c2' : '{SLATE}',
  gridColor: dark ? '#26314a' : '#eceff4', domainColor: dark ? '#26314a' : '#d8dde6'}},
  legend: {{labelColor: dark ? '#e9edf5' : '{INK}', titleColor: dark ? '#a7b1c2' : '{SLATE}'}}, view: {{stroke: null}}}};
for (const [id, spec] of Object.entries(specs)) {{ spec.config = cfg; vegaEmbed('#' + id, spec, {{actions: false}}); }}
</script>
</body></html>"""


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(build())
    (OUT / "evaria-mark.svg").write_text((ROOT / "assets" / "evaria-mark.svg").read_text())
    print(f"written {OUT / 'index.html'}")


if __name__ == "__main__":
    main()
