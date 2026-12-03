# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/tapdual/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.74 | 5.4 | -2.51 | 0.85 | -0.82 | 35 |
| Robust mean-variance | -1.33 | 5 | -3 | 0.74 | -0.8 | 35 |
| Benchmark: 60/40 stocks/bonds | -2.04 | 14.2 | -6.07 | 2.72 | -2.53 | 35 |
| Equal weight | -2.36 | 11.7 | -6.51 | 2.03 | -1.53 | 35 |
| Benchmark: US stocks (SPY) | -4.05 | 25.2 | -10.77 | 4.71 | -4.41 | 35 |
| Markowitz | -8.23 | 13.2 | -12.19 | 1.27 | -1.88 | 35 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 49 | -3 | -7 | 18 |
| Robust mean-variance | 46 | 1 | -6 | 18 |
| Equal weight | 51 | 44 | 41 | 18 |
| Benchmark: 60/40 stocks/bonds | 46 | 55 | 55 | 18 |
| Markowitz | 46 | 55 | 18 | 18 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -0.04 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | 0.85 |
| Equal weight | -0.02 | -2.88 | 0.56 |
| Markowitz | -1.63 | -8.33 | 1.77 |
| Minimum variance | 1.8 | -1.68 | -0.83 |
| Robust mean-variance | 1.61 | -2.26 | -0.66 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 81.1 | 1.5 |
| Robust mean-variance | IEF | 76.1 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 60 | 1.9 |
| Markowitz | DBC | 50.2 | 2.3 |
| Equal weight | GLD | 11.4 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| TLT | -2.88 | 1.67 |
| IEF | -1.81 | 1.1 |
| LQD | -1.27 | 0.69 |
| VNQ | 0.06 | 5.94 |
| DBC | 2.36 | -10.06 |
| EFA | 2.85 | -0.72 |
| SPY | 3.14 | -3.95 |
| GLD | 4.69 | -8.82 |
| EEM | 7.36 | -5.96 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 35 | 0.4 | 2 | 1 | 2.15 | 2.53 |
| Benchmark: US stocks (SPY) | 35 | 0.4 | 2 | 2 | 3.76 | 4.41 |
| Equal weight | 35 | 0.4 | 0 | 0 | 1.83 | 1.53 |
| Markowitz | 35 | 0.4 | 1 | 1 | 2.03 | 1.88 |
| Minimum variance | 35 | 0.4 | 1 | 0 | 1.06 | 0.82 |
| Robust mean-variance | 35 | 0.4 | 1 | 0 | 0.91 | 0.8 |
