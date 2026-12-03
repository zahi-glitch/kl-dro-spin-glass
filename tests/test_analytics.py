"""Live risk monitor and SQL analytics, on synthetic prices: the SQL answers are checked against pandas."""
import json

import numpy as np
import pytest

pd = pytest.importorskip("pandas")

from tapdual import analytics, live  # noqa: E402


@pytest.fixture(scope="module")
def run():
    rng = np.random.default_rng(1)
    R = rng.standard_t(5, (800, len(live.UNIVERSE))) * 0.008 + 0.0002
    prices = pd.DataFrame(100 * np.cumprod(1 + R, 0), index=pd.bdate_range("2023-01-02", periods=800),
                          columns=list(live.UNIVERSE))
    start = prices.index[-70].date()
    v = live.simulate(prices, start, 10_000.0)
    return prices, v, live.risk_monitor(prices, v)


@pytest.fixture(scope="module")
def records(run, tmp_path_factory):
    prices, v, risk = run
    d = tmp_path_factory.mktemp("records")
    (d / "virtual_portfolio.json").write_text(json.dumps({"start": v.start.isoformat(), "capital": v.capital}))
    pd.DataFrame({"date": [x.isoformat() for x in v.dates], **v.values}).to_csv(d / "virtual_values.csv", index=False)
    rows = [(day.isoformat(), n, t, x) for n, W in v.weights_path.items()
            for day, w in zip(v.dates, W) for t, x in zip(v.tickers, w)]
    pd.DataFrame(rows, columns=["date", "strategy", "ticker", "weight"]).to_csv(d / "virtual_weights.csv", index=False)
    since = prices.loc[str(v.start):]
    since.rename_axis("date").reset_index().melt(id_vars="date", var_name="ticker", value_name="close") \
        .assign(date=lambda x: x["date"].dt.date.astype(str)).to_csv(d / "fund_prices.csv", index=False)
    risk.to_csv(d / "risk_forecasts.csv", index=False)
    return d


def test_weights_path(run):
    _, v, _ = run
    for name, W in v.weights_path.items():
        assert W.shape == (len(v.dates), len(v.tickers))
        assert np.allclose(W.sum(1), 1) and np.allclose(W[-1], v.weights_now[name])


def test_risk_monitor_shape_and_realised_loss(run):
    prices, v, risk = run
    assert len(risk) == len(v.values) * len(v.dates)
    assert risk["loss"].isna().sum() == len(v.values)              # the latest forecast: no outcome yet
    assert (risk["robust_es975_filtered"] >= risk["es975_filtered"] - 1e-9).all()
    # the realised loss is the next day's change in value on days without a rebalance (no costs)
    eq = risk[risk["strategy"] == "Equal weight"].reset_index(drop=True)
    val = v.values["Equal weight"]
    months = [d.month for d in v.dates]
    for j in range(len(v.dates) - 1):
        if months[j + 1] == months[j]:
            assert eq.loc[j, "loss"] == pytest.approx(-100 * (val[j + 1] / val[j] - 1), abs=1e-9)


def test_risk_monitor_uses_only_the_past(run):
    prices, v, risk = run
    shocked = prices.copy()
    shocked.iloc[-10:] *= 1.5                                     # change the last 10 closes
    v2 = live.simulate(shocked, v.start, v.capital)
    risk2 = live.risk_monitor(shocked, v2)
    cut = prices.index[-11].date().isoformat()                    # forecasts made up to this close
    cols = live.RISK_COLUMNS
    a = risk[risk["as_of"] <= cut].reset_index(drop=True)
    b = risk2[risk2["as_of"] <= cut].reset_index(drop=True)
    pd.testing.assert_frame_equal(a[cols], b[cols])


def test_sql_performance_matches_pandas(records):
    con = analytics.build(records)
    perf = analytics.query(con, "performance.sql").set_index("strategy")
    vals = pd.read_csv(records / "virtual_values.csv").set_index("date")
    for name in vals.columns:
        s = vals[name]
        r = s.pct_change().dropna()
        assert perf.loc[name, "total_return_pct"] == pytest.approx(round(100 * (s.iloc[-1] / 10_000 - 1), 2))
        assert perf.loc[name, "max_drawdown_pct"] == pytest.approx(round(100 * (s / s.cummax() - 1).min(), 2))
        assert perf.loc[name, "annual_volatility_pct"] == pytest.approx(round(100 * r.std() * np.sqrt(252), 1))
        assert perf.loc[name, "worst_day_pct"] == pytest.approx(round(100 * r.min(), 2))


def test_sql_monthly_and_market(records):
    con = analytics.build(records)
    vals = pd.read_csv(records / "virtual_values.csv", parse_dates=["date"]).set_index("date")
    month_end = vals.groupby(vals.index.to_period("M")).last()
    expected = pd.concat([pd.DataFrame([10_000.0] * len(vals.columns), index=vals.columns).T, month_end])
    expected = (100 * expected.pct_change().iloc[1:]).round(2)
    got = analytics.query(con, "monthly_returns.sql").pivot(index="month", columns="strategy", values="return_pct")
    assert np.allclose(got.to_numpy(), expected[got.columns].to_numpy())

    r = vals.pct_change().dropna()
    mkt = r["Benchmark: US stocks (SPY)"]
    cap = analytics.query(con, "vs_market.sql").set_index("strategy")
    for name in cap.index:
        down = r.loc[mkt < 0, name].mean() / mkt[mkt < 0].mean()
        assert cap.loc[name, "downside_capture_pct"] == pytest.approx(round(100 * down))


def test_sql_concentration_and_risk(records, run):
    _, v, risk = run
    con = analytics.build(records)
    conc = analytics.query(con, "concentration.sql").set_index("strategy")
    for name, w in v.weights_now.items():
        assert conc.loc[name, "effective_holdings"] == pytest.approx(round(1 / np.sum(w ** 2), 1))
        assert conc.loc[name, "largest_holding"] == v.tickers[int(np.argmax(w))]
    exc = analytics.query(con, "risk_exceptions.sql").set_index("strategy")
    done = risk.dropna(subset=["loss"])
    for name, d in done.groupby("strategy"):
        assert exc.loc[name, "exceptions_var99_filtered"] == int((d["loss"] > d["var99_filtered"]).sum())


def test_report_skips_missing_tables(records, tmp_path):
    (tmp_path / "virtual_values.csv").write_text((records / "virtual_values.csv").read_text())
    (tmp_path / "virtual_portfolio.json").write_text((records / "virtual_portfolio.json").read_text())
    text = analytics.report(tmp_path)
    assert "Performance since the start" in text and "Concentration" not in text
    full = analytics.report(records)
    for title in ("Concentration today", "What moved", "Risk forecasts against reality", "Monthly returns"):
        assert title in full
