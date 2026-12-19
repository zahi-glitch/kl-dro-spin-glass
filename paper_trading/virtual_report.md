# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-17 (45 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,651.08 | -348.92 | -3.49% |
| Markowitz | $8,879.28 | -1,120.72 | -11.21% |
| Minimum variance | $9,974.44 | -25.56 | -0.26% |
| Robust mean-variance | $9,894.93 | -105.07 | -1.05% |
| Benchmark: US stocks (SPY) | $9,334.99 | -665.01 | -6.65% |
| Benchmark: 60/40 stocks/bonds | $9,683.60 | -316.40 | -3.16% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.33% | 2.40% | 2.97% | 0 of 45 days (expected 0.5) |
| Markowitz | 3.27% | 3.34% | 4.16% | 1 of 45 days (expected 0.5) |
| Minimum variance | 0.82% | 0.79% | 0.93% | 0 of 45 days (expected 0.5) |
| Robust mean-variance | 0.72% | 0.74% | 0.91% | 0 of 45 days (expected 0.5) |
| Benchmark: US stocks (SPY) | 6.23% | 5.66% | 7.82% | 2 of 45 days (expected 0.5) |
| Benchmark: 60/40 stocks/bonds | 3.18% | 2.90% | 4.02% | 1 of 45 days (expected 0.5) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
