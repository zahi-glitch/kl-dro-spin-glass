# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.59 | 4.8 | -2.51 | 0.85 | -0.82 | 47 |
| Robust mean-variance | -1.43 | 4.6 | -3 | 0.74 | -0.8 | 47 |
| Benchmark: 60/40 stocks/bonds | -2.04 | 13.9 | -6.07 | 2.72 | -2.53 | 47 |
| Equal weight | -3.67 | 11.5 | -6.51 | 2.03 | -1.79 | 47 |
| Benchmark: US stocks (SPY) | -4.74 | 25.1 | -10.93 | 4.71 | -4.41 | 47 |
| Markowitz | -11.85 | 14.1 | -13.67 | 1.99 | -2.34 | 47 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 49 | -3 | -5 | 23 |
| Robust mean-variance | 47 | 1 | -4 | 23 |
| Equal weight | 51 | 44 | 37 | 23 |
| Benchmark: 60/40 stocks/bonds | 47 | 54 | 56 | 23 |
| Markowitz | 47 | 59 | 19 | 23 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -0.05 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | 0.13 |
| Equal weight | -0.02 | -2.88 | -0.8 |
| Markowitz | -1.63 | -8.33 | -2.25 |
| Minimum variance | 1.8 | -1.68 | -0.68 |
| Robust mean-variance | 1.61 | -2.26 | -0.75 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 82 | 1.4 |
| Robust mean-variance | IEF | 77.3 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 59.7 | 1.9 |
| Markowitz | DBC | 49.7 | 2.3 |
| Equal weight | VNQ | 11.4 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| TLT | -2.47 | 2.63 |
| GLD | -1.21 | -11.89 |
| IEF | -1.06 | 2.18 |
| LQD | -0.55 | 1.57 |
| DBC | -0.14 | -14.56 |
| VNQ | 1.49 | 6.52 |
| EFA | 1.75 | -3.41 |
| EEM | 3.34 | -9.38 |
| SPY | 5.22 | -4.64 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 47 | 0.5 | 2 | 1 | 2.38 | 2.53 |
| Benchmark: US stocks (SPY) | 47 | 0.5 | 3 | 2 | 4.3 | 4.41 |
| Equal weight | 47 | 0.5 | 0 | 0 | 1.95 | 1.79 |
| Markowitz | 47 | 0.5 | 2 | 1 | 2.26 | 2.34 |
| Minimum variance | 47 | 0.5 | 1 | 0 | 1.02 | 0.82 |
| Robust mean-variance | 47 | 0.5 | 1 | 0 | 0.87 | 0.8 |
