# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/tapdual/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.62 | 5.5 | -2.51 | 0.85 | -0.82 | 34 |
| Robust mean-variance | -1.19 | 5.1 | -3 | 0.74 | -0.8 | 34 |
| Benchmark: 60/40 stocks/bonds | -2.05 | 14.4 | -6.07 | 2.72 | -2.53 | 34 |
| Equal weight | -2.69 | 11.9 | -6.51 | 2.03 | -1.53 | 34 |
| Benchmark: US stocks (SPY) | -4.09 | 25.6 | -10.77 | 4.71 | -4.41 | 34 |
| Markowitz | -7.99 | 13.3 | -12.19 | 1.27 | -1.88 | 34 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 50 | -3 | -6 | 18 |
| Robust mean-variance | 47 | 1 | -5 | 18 |
| Equal weight | 50 | 44 | 39 | 18 |
| Benchmark: 60/40 stocks/bonds | 47 | 55 | 55 | 18 |
| Markowitz | 47 | 55 | 19 | 18 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -0.06 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | 0.81 |
| Equal weight | -0.02 | -2.88 | 0.22 |
| Markowitz | -1.63 | -8.33 | 2.03 |
| Minimum variance | 1.8 | -1.68 | -0.71 |
| Robust mean-variance | 1.61 | -2.26 | -0.51 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 81.1 | 1.5 |
| Robust mean-variance | IEF | 76 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 60 | 1.9 |
| Markowitz | DBC | 50.5 | 2.3 |
| Equal weight | GLD | 11.2 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| TLT | -2.07 | 1.58 |
| IEF | -1.34 | 1.12 |
| LQD | -0.85 | 0.63 |
| VNQ | 0.68 | 5.61 |
| SPY | 2.79 | -3.99 |
| EFA | 3.01 | -0.87 |
| GLD | 3.06 | -10.79 |
| DBC | 4.03 | -9.34 |
| EEM | 5.77 | -6.88 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 34 | 0.3 | 2 | 1 | 2.11 | 2.53 |
| Benchmark: US stocks (SPY) | 34 | 0.3 | 2 | 2 | 3.69 | 4.41 |
| Equal weight | 34 | 0.3 | 0 | 0 | 1.82 | 1.53 |
| Markowitz | 34 | 0.3 | 1 | 1 | 2 | 1.88 |
| Minimum variance | 34 | 0.3 | 1 | 0 | 1.06 | 0.82 |
| Robust mean-variance | 34 | 0.3 | 1 | 0 | 0.91 | 0.8 |
