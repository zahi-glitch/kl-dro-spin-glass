# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-09 (39 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,790.04 | -209.96 | -2.10% |
| Markowitz | $9,113.90 | -886.10 | -8.86% |
| Minimum variance | $10,010.70 | +10.70 | +0.11% |
| Robust mean-variance | $9,940.66 | -59.34 | -0.59% |
| Benchmark: US stocks (SPY) | $9,407.81 | -592.19 | -5.92% |
| Benchmark: 60/40 stocks/bonds | $9,732.20 | -267.80 | -2.68% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.16% | 2.23% | 2.79% | 0 of 39 days (expected 0.4) |
| Markowitz | 2.61% | 2.63% | 3.33% | 1 of 39 days (expected 0.4) |
| Minimum variance | 0.95% | 0.91% | 1.08% | 0 of 39 days (expected 0.4) |
| Robust mean-variance | 0.83% | 0.86% | 1.05% | 0 of 39 days (expected 0.4) |
| Benchmark: US stocks (SPY) | 5.52% | 5.02% | 6.93% | 2 of 39 days (expected 0.4) |
| Benchmark: 60/40 stocks/bonds | 2.90% | 2.65% | 3.67% | 1 of 39 days (expected 0.4) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
