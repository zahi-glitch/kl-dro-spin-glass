# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-16 (44 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,546.46 | -453.54 | -4.54% |
| Markowitz | $8,705.64 | -1,294.36 | -12.94% |
| Minimum variance | $9,987.94 | -12.06 | -0.12% |
| Robust mean-variance | $9,895.62 | -104.38 | -1.04% |
| Benchmark: US stocks (SPY) | $9,036.56 | -963.44 | -9.63% |
| Benchmark: 60/40 stocks/bonds | $9,527.31 | -472.69 | -4.73% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.23% | 2.28% | 2.83% | 0 of 44 days (expected 0.4) |
| Markowitz | 2.98% | 3.04% | 3.79% | 1 of 44 days (expected 0.4) |
| Minimum variance | 0.86% | 0.81% | 0.96% | 0 of 44 days (expected 0.4) |
| Robust mean-variance | 0.75% | 0.77% | 0.94% | 0 of 44 days (expected 0.4) |
| Benchmark: US stocks (SPY) | 5.61% | 5.09% | 7.03% | 2 of 44 days (expected 0.4) |
| Benchmark: 60/40 stocks/bonds | 2.84% | 2.60% | 3.59% | 1 of 44 days (expected 0.4) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
