# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-07 (37 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,705.80 | -294.20 | -2.94% |
| Markowitz | $9,044.77 | -955.23 | -9.55% |
| Minimum variance | $9,940.84 | -59.16 | -0.59% |
| Robust mean-variance | $9,870.90 | -129.10 | -1.29% |
| Benchmark: US stocks (SPY) | $9,360.95 | -639.05 | -6.39% |
| Benchmark: 60/40 stocks/bonds | $9,677.85 | -322.15 | -3.22% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.23% | 2.29% | 2.85% | 0 of 37 days (expected 0.4) |
| Markowitz | 2.74% | 2.76% | 3.49% | 1 of 37 days (expected 0.4) |
| Minimum variance | 1.02% | 0.98% | 1.16% | 0 of 37 days (expected 0.4) |
| Robust mean-variance | 0.86% | 0.89% | 1.10% | 0 of 37 days (expected 0.4) |
| Benchmark: US stocks (SPY) | 5.86% | 5.32% | 7.35% | 2 of 37 days (expected 0.4) |
| Benchmark: 60/40 stocks/bonds | 3.07% | 2.80% | 3.88% | 1 of 37 days (expected 0.4) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
