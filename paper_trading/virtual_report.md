# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-04 (36 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,751.64 | -248.36 | -2.48% |
| Markowitz | $9,111.31 | -888.69 | -8.89% |
| Minimum variance | $9,952.61 | -47.39 | -0.47% |
| Robust mean-variance | $9,887.14 | -112.86 | -1.13% |
| Benchmark: US stocks (SPY) | $9,451.04 | -548.96 | -5.49% |
| Benchmark: 60/40 stocks/bonds | $9,729.18 | -270.82 | -2.71% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.28% | 2.34% | 2.92% | 0 of 36 days (expected 0.4) |
| Markowitz | 2.77% | 2.79% | 3.53% | 1 of 36 days (expected 0.4) |
| Minimum variance | 1.04% | 1.00% | 1.19% | 0 of 36 days (expected 0.4) |
| Robust mean-variance | 0.87% | 0.91% | 1.12% | 0 of 36 days (expected 0.4) |
| Benchmark: US stocks (SPY) | 5.98% | 5.43% | 7.50% | 2 of 36 days (expected 0.4) |
| Benchmark: 60/40 stocks/bonds | 3.15% | 2.87% | 3.98% | 1 of 36 days (expected 0.4) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
