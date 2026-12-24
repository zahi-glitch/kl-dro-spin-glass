# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-23 (49 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,654.63 | -345.37 | -3.45% |
| Markowitz | $8,845.96 | -1,154.04 | -11.54% |
| Minimum variance | $9,945.17 | -54.83 | -0.55% |
| Robust mean-variance | $9,862.10 | -137.90 | -1.38% |
| Benchmark: US stocks (SPY) | $9,564.68 | -435.32 | -4.35% |
| Benchmark: 60/40 stocks/bonds | $9,820.84 | -179.16 | -1.79% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.09% | 2.14% | 2.63% | 0 of 49 days (expected 0.5) |
| Markowitz | 2.93% | 3.02% | 3.77% | 1 of 49 days (expected 0.5) |
| Minimum variance | 0.85% | 0.80% | 0.94% | 0 of 49 days (expected 0.5) |
| Robust mean-variance | 0.77% | 0.78% | 0.95% | 0 of 49 days (expected 0.5) |
| Benchmark: US stocks (SPY) | 5.72% | 5.20% | 7.18% | 2 of 49 days (expected 0.5) |
| Benchmark: 60/40 stocks/bonds | 2.98% | 2.72% | 3.77% | 1 of 49 days (expected 0.5) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
