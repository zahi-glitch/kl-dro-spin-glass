# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.26 | 4.8 | -2.51 | 0.85 | -0.82 | 45 |
| Robust mean-variance | -1.05 | 4.5 | -3 | 0.74 | -0.8 | 45 |
| Benchmark: 60/40 stocks/bonds | -3.16 | 14 | -6.07 | 2.72 | -2.53 | 45 |
| Equal weight | -3.49 | 11.7 | -6.51 | 2.03 | -1.79 | 45 |
| Benchmark: US stocks (SPY) | -6.65 | 25.4 | -10.93 | 4.71 | -4.41 | 45 |
| Markowitz | -11.21 | 14.3 | -13.67 | 1.99 | -2.34 | 45 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 51 | -3 | -4 | 23 |
| Robust mean-variance | 49 | 1 | -2 | 23 |
| Equal weight | 53 | 44 | 41 | 23 |
| Benchmark: 60/40 stocks/bonds | 49 | 54 | 56 | 23 |
| Markowitz | 49 | 59 | 24 | 23 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -1.19 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | -1.88 |
| Equal weight | -0.02 | -2.88 | -0.61 |
| Markowitz | -1.63 | -8.33 | -1.53 |
| Minimum variance | 1.8 | -1.68 | -0.35 |
| Robust mean-variance | 1.61 | -2.26 | -0.37 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 81.8 | 1.5 |
| Robust mean-variance | IEF | 77.1 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 59.2 | 1.9 |
| Markowitz | DBC | 50.6 | 2.3 |
| Equal weight | GLD | 11.5 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| TLT | -1.19 | 2.98 |
| EFA | -0.56 | -4.68 |
| DBC | -0.41 | -12.37 |
| IEF | -0.38 | 2.31 |
| LQD | -0.29 | 1.59 |
| GLD | 0.31 | -9.79 |
| VNQ | 1.57 | 6.15 |
| SPY | 2.22 | -6.56 |
| EEM | 2.35 | -9.4 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 45 | 0.5 | 2 | 1 | 2.34 | 2.53 |
| Benchmark: US stocks (SPY) | 45 | 0.5 | 3 | 2 | 4.21 | 4.41 |
| Equal weight | 45 | 0.5 | 0 | 0 | 1.94 | 1.79 |
| Markowitz | 45 | 0.5 | 2 | 1 | 2.22 | 2.34 |
| Minimum variance | 45 | 0.5 | 1 | 0 | 1.03 | 0.82 |
| Robust mean-variance | 45 | 0.5 | 1 | 0 | 0.88 | 0.8 |
