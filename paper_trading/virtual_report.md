# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-03 (35 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,764.09 | -235.91 | -2.36% |
| Markowitz | $9,177.20 | -822.80 | -8.23% |
| Minimum variance | $9,925.77 | -74.23 | -0.74% |
| Robust mean-variance | $9,866.53 | -133.47 | -1.33% |
| Benchmark: US stocks (SPY) | $9,595.13 | -404.87 | -4.05% |
| Benchmark: 60/40 stocks/bonds | $9,796.27 | -203.73 | -2.04% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.36% | 2.44% | 3.02% | 0 of 35 days (expected 0.4) |
| Markowitz | 2.81% | 2.82% | 3.58% | 1 of 35 days (expected 0.4) |
| Minimum variance | 1.04% | 1.00% | 1.19% | 0 of 35 days (expected 0.4) |
| Robust mean-variance | 0.88% | 0.92% | 1.13% | 0 of 35 days (expected 0.4) |
| Benchmark: US stocks (SPY) | 6.00% | 5.45% | 7.52% | 2 of 35 days (expected 0.4) |
| Benchmark: 60/40 stocks/bonds | 3.23% | 2.94% | 4.08% | 1 of 35 days (expected 0.4) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
