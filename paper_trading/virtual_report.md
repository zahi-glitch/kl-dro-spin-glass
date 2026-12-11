# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-10 (40 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,614.80 | -385.20 | -3.85% |
| Markowitz | $8,901.00 | -1,099.00 | -10.99% |
| Minimum variance | $10,000.37 | +0.37 | +0.00% |
| Robust mean-variance | $9,919.66 | -80.34 | -0.80% |
| Benchmark: US stocks (SPY) | $9,131.97 | -868.03 | -8.68% |
| Benchmark: 60/40 stocks/bonds | $9,574.16 | -425.84 | -4.26% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.47% | 2.54% | 3.15% | 0 of 40 days (expected 0.4) |
| Markowitz | 3.10% | 3.17% | 3.93% | 1 of 40 days (expected 0.4) |
| Minimum variance | 0.93% | 0.89% | 1.06% | 0 of 40 days (expected 0.4) |
| Robust mean-variance | 0.82% | 0.85% | 1.04% | 0 of 40 days (expected 0.4) |
| Benchmark: US stocks (SPY) | 6.00% | 5.45% | 7.53% | 2 of 40 days (expected 0.4) |
| Benchmark: 60/40 stocks/bonds | 3.10% | 2.83% | 3.91% | 1 of 40 days (expected 0.4) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
