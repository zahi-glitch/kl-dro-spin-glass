# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-11 (41 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,620.78 | -379.22 | -3.79% |
| Markowitz | $8,813.41 | -1,186.59 | -11.87% |
| Minimum variance | $9,994.29 | -5.71 | -0.06% |
| Robust mean-variance | $9,906.43 | -93.57 | -0.94% |
| Benchmark: US stocks (SPY) | $9,155.21 | -844.79 | -8.45% |
| Benchmark: 60/40 stocks/bonds | $9,597.53 | -402.47 | -4.02% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.40% | 2.47% | 3.06% | 0 of 41 days (expected 0.4) |
| Markowitz | 3.10% | 3.17% | 3.95% | 1 of 41 days (expected 0.4) |
| Minimum variance | 0.92% | 0.87% | 1.02% | 0 of 41 days (expected 0.4) |
| Robust mean-variance | 0.81% | 0.83% | 1.02% | 0 of 41 days (expected 0.4) |
| Benchmark: US stocks (SPY) | 5.82% | 5.29% | 7.30% | 2 of 41 days (expected 0.4) |
| Benchmark: 60/40 stocks/bonds | 3.01% | 2.75% | 3.80% | 1 of 41 days (expected 0.4) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
