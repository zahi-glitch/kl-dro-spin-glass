# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-24 (50 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,683.79 | -316.21 | -3.16% |
| Markowitz | $8,859.09 | -1,140.91 | -11.41% |
| Minimum variance | $9,941.08 | -58.92 | -0.59% |
| Robust mean-variance | $9,857.98 | -142.02 | -1.42% |
| Benchmark: US stocks (SPY) | $9,640.08 | -359.92 | -3.60% |
| Benchmark: 60/40 stocks/bonds | $9,866.25 | -133.75 | -1.34% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.05% | 2.09% | 2.57% | 0 of 50 days (expected 0.5) |
| Markowitz | 2.84% | 2.93% | 3.66% | 1 of 50 days (expected 0.5) |
| Minimum variance | 0.82% | 0.78% | 0.91% | 0 of 50 days (expected 0.5) |
| Robust mean-variance | 0.75% | 0.76% | 0.93% | 0 of 50 days (expected 0.5) |
| Benchmark: US stocks (SPY) | 5.60% | 5.08% | 7.02% | 2 of 50 days (expected 0.5) |
| Benchmark: 60/40 stocks/bonds | 2.93% | 2.67% | 3.71% | 1 of 50 days (expected 0.5) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
