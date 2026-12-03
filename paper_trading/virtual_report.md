# Virtual $10,000

Invested at the close of 2026-10-14; latest prices 2026-12-02 (34 trading days, 2 monthly rebalances). Educational, no real money.

| strategy | worth now | gain ($) | gain (%) |
|---|---|---|---|
| Equal weight | $9,731.25 | -268.75 | -2.69% |
| Markowitz | $9,200.92 | -799.08 | -7.99% |
| Minimum variance | $9,938.18 | -61.82 | -0.62% |
| Robust mean-variance | $9,881.16 | -118.84 | -1.19% |
| Benchmark: US stocks (SPY) | $9,590.97 | -409.03 | -4.09% |
| Benchmark: 60/40 stocks/bonds | $9,794.59 | -205.41 | -2.05% |

Day-by-day values: `virtual_values.csv`. Updated automatically on weekdays.

## Risk monitor: the next trading day

From each portfolio's current holdings and the last 250 days, rescaled by today's volatility (filtered historical simulation). Robust ES: the worst ES over a KL ball around the data (model risk).

| strategy | VaR 99% | ES 97.5% | robust ES 97.5% | VaR exceeded so far |
|---|---|---|---|---|
| Equal weight | 2.41% | 2.49% | 3.08% | 0 of 34 days (expected 0.3) |
| Markowitz | 2.89% | 2.90% | 3.67% | 1 of 34 days (expected 0.3) |
| Minimum variance | 1.06% | 1.03% | 1.22% | 0 of 34 days (expected 0.3) |
| Robust mean-variance | 0.89% | 0.94% | 1.16% | 0 of 34 days (expected 0.3) |
| Benchmark: US stocks (SPY) | 6.18% | 5.62% | 7.76% | 2 of 34 days (expected 0.3) |
| Benchmark: 60/40 stocks/bonds | 3.33% | 3.03% | 4.21% | 1 of 34 days (expected 0.3) |

All history: `risk_forecasts.csv`. More questions answered in SQL: `analytics.md`.
