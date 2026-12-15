# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | 0.05 | 4.9 | -2.51 | 0.85 | -0.82 | 42 |
| Robust mean-variance | -0.88 | 4.7 | -3 | 0.74 | -0.8 | 42 |
| Equal weight | -4.29 | 11.8 | -6.51 | 2.03 | -1.79 | 42 |
| Benchmark: 60/40 stocks/bonds | -4.52 | 13.7 | -6.07 | 2.72 | -2.53 | 42 |
| Benchmark: US stocks (SPY) | -9.47 | 24.5 | -10.77 | 4.71 | -4.41 | 42 |
| Markowitz | -12.67 | 13.5 | -12.99 | 1.27 | -2.34 | 42 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 52 | -3 | -3 | 22 |
| Robust mean-variance | 50 | 1 | -2 | 22 |
| Equal weight | 55 | 44 | 44 | 22 |
| Benchmark: 60/40 stocks/bonds | 50 | 54 | 58 | 22 |
| Markowitz | 50 | 59 | 16 | 22 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -2.58 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | -4.84 |
| Equal weight | -0.02 | -2.88 | -1.43 |
| Markowitz | -1.63 | -8.33 | -3.15 |
| Minimum variance | 1.8 | -1.68 | -0.04 |
| Robust mean-variance | 1.61 | -2.26 | -0.2 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 82.4 | 1.4 |
| Robust mean-variance | IEF | 77.7 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 58.2 | 1.9 |
| Markowitz | DBC | 50.2 | 2.3 |
| Equal weight | TLT | 11.6 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| EFA | -3.93 | -5.08 |
| SPY | -3.29 | -9.38 |
| GLD | -3.18 | -10.81 |
| DBC | -3.16 | -14.44 |
| EEM | -2.71 | -12.32 |
| VNQ | -1.49 | 4.95 |
| LQD | 0.77 | 2.13 |
| IEF | 1.17 | 3.28 |
| TLT | 2.12 | 5.23 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 42 | 0.4 | 2 | 1 | 2.3 | 2.53 |
| Benchmark: US stocks (SPY) | 42 | 0.4 | 3 | 2 | 4.11 | 4.41 |
| Equal weight | 42 | 0.4 | 0 | 0 | 1.91 | 1.79 |
| Markowitz | 42 | 0.4 | 2 | 1 | 2.16 | 2.34 |
| Minimum variance | 42 | 0.4 | 1 | 0 | 1.04 | 0.82 |
| Robust mean-variance | 42 | 0.4 | 1 | 0 | 0.89 | 0.8 |
