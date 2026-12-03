# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/tapdual/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.65 | 5.6 | -2.51 | 0.85 | -0.82 | 33 |
| Robust mean-variance | -1.26 | 5.2 | -3 | 0.74 | -0.8 | 33 |
| Benchmark: 60/40 stocks/bonds | -1.99 | 14.6 | -6.07 | 2.72 | -2.53 | 33 |
| Equal weight | -2.98 | 12 | -6.51 | 2.03 | -1.53 | 33 |
| Benchmark: US stocks (SPY) | -4.07 | 26 | -10.77 | 4.71 | -4.41 | 33 |
| Markowitz | -8.68 | 13.3 | -12.19 | 1.27 | -1.88 | 33 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 48 | -3 | -6 | 17 |
| Robust mean-variance | 45 | 2 | -5 | 17 |
| Equal weight | 48 | 46 | 39 | 17 |
| Benchmark: 60/40 stocks/bonds | 48 | 54 | 55 | 17 |
| Markowitz | 45 | 59 | 19 | 17 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | 0 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | 0.84 |
| Equal weight | -0.02 | -2.88 | -0.09 |
| Markowitz | -1.63 | -8.33 | 1.27 |
| Minimum variance | 1.8 | -1.68 | -0.74 |
| Robust mean-variance | 1.61 | -2.26 | -0.59 |
