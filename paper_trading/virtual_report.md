# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-08 (38 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,707.98 | -292.02 | -2.92% |
| Markowitz | $9,067.87 | -932.13 | -9.32% |
| Minimum variance | $9,939.16 | -60.84 | -0.61% |
| Robust mean-variance | $9,871.20 | -128.80 | -1.29% |
| Benchmark: US stocks (SPY) | $9,402.75 | -597.25 | -5.97% |
| Benchmark: 60/40 stocks/bonds | $9,699.14 | -300.86 | -3.01% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.16% | 2.22% | 2.77% | 0 of 38 days (expected 0.4) |
| Markowitz | 2.66% | 2.68% | 3.40% | 1 of 38 days (expected 0.4) |
| Minimum variance | 0.98% | 0.95% | 1.12% | 0 of 38 days (expected 0.4) |
| Robust mean-variance | 0.83% | 0.87% | 1.06% | 0 of 38 days (expected 0.4) |
| Benchmark: US stocks (SPY) | 5.70% | 5.18% | 7.15% | 2 of 38 days (expected 0.4) |
| Benchmark: 60/40 stocks/bonds | 2.99% | 2.73% | 3.78% | 1 of 38 days (expected 0.4) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
