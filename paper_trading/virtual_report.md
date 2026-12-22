# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-21 (47 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,632.93 | -367.07 | -3.67% |
| Markowitz | $8,815.17 | -1,184.83 | -11.85% |
| Minimum variance | $9,941.32 | -58.68 | -0.59% |
| Robust mean-variance | $9,857.26 | -142.74 | -1.43% |
| Benchmark: US stocks (SPY) | $9,526.13 | -473.87 | -4.74% |
| Benchmark: 60/40 stocks/bonds | $9,795.87 | -204.13 | -2.04% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.21% | 2.27% | 2.78% | 0 of 47 days (expected 0.5) |
| Markowitz | 3.11% | 3.20% | 3.99% | 1 of 47 days (expected 0.5) |
| Minimum variance | 0.89% | 0.85% | 1.00% | 0 of 47 days (expected 0.5) |
| Robust mean-variance | 0.81% | 0.82% | 1.01% | 0 of 47 days (expected 0.5) |
| Benchmark: US stocks (SPY) | 6.03% | 5.48% | 7.56% | 2 of 47 days (expected 0.5) |
| Benchmark: 60/40 stocks/bonds | 3.13% | 2.85% | 3.96% | 1 of 47 days (expected 0.5) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
