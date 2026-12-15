# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-14 (42 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,571.43 | -428.57 | -4.29% |
| Markowitz | $8,733.39 | -1,266.61 | -12.67% |
| Minimum variance | $10,005.36 | +5.36 | +0.05% |
| Robust mean-variance | $9,911.93 | -88.07 | -0.88% |
| Benchmark: US stocks (SPY) | $9,053.18 | -946.82 | -9.47% |
| Benchmark: 60/40 stocks/bonds | $9,547.92 | -452.08 | -4.52% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.35% | 2.41% | 2.98% | 0 of 42 days (expected 0.4) |
| Markowitz | 3.08% | 3.16% | 3.93% | 1 of 42 days (expected 0.4) |
| Minimum variance | 0.90% | 0.85% | 1.00% | 0 of 42 days (expected 0.4) |
| Robust mean-variance | 0.80% | 0.81% | 0.99% | 0 of 42 days (expected 0.4) |
| Benchmark: US stocks (SPY) | 5.74% | 5.21% | 7.20% | 2 of 42 days (expected 0.4) |
| Benchmark: 60/40 stocks/bonds | 2.93% | 2.67% | 3.70% | 1 of 42 days (expected 0.4) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
