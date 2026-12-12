# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.06 | 5 | -2.51 | 0.85 | -0.82 | 41 |
| Robust mean-variance | -0.94 | 4.7 | -3 | 0.74 | -0.8 | 41 |
| Equal weight | -3.79 | 11.9 | -6.51 | 2.03 | -1.79 | 41 |
| Benchmark: 60/40 stocks/bonds | -4.02 | 13.8 | -6.07 | 2.72 | -2.53 | 41 |
| Benchmark: US stocks (SPY) | -8.45 | 24.7 | -10.77 | 4.71 | -4.41 | 41 |
| Markowitz | -11.87 | 13.6 | -12.19 | 1.27 | -2.34 | 41 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 51 | -2 | -3 | 21 |
| Robust mean-variance | 49 | 2 | -2 | 21 |
| Equal weight | 54 | 44 | 44 | 21 |
| Benchmark: 60/40 stocks/bonds | 49 | 54 | 58 | 21 |
| Markowitz | 49 | 58 | 16 | 21 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -2.07 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | -3.77 |
| Equal weight | -0.02 | -2.88 | -0.92 |
| Markowitz | -1.63 | -8.33 | -2.27 |
| Minimum variance | 1.8 | -1.68 | -0.15 |
| Robust mean-variance | 1.61 | -2.26 | -0.26 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 82.2 | 1.4 |
| Robust mean-variance | IEF | 77.5 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 58.6 | 1.9 |
| Markowitz | DBC | 50.2 | 2.3 |
| Equal weight | GLD | 11.6 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| DBC | -3.46 | -13.75 |
| SPY | -3.13 | -8.36 |
| EEM | -3.09 | -11.01 |
| EFA | -3.07 | -4.19 |
| VNQ | -1.84 | 4.99 |
| GLD | -1.76 | -9.36 |
| LQD | 0.53 | 1.92 |
| IEF | 0.94 | 2.94 |
| TLT | 1.58 | 4.52 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 41 | 0.4 | 2 | 1 | 2.28 | 2.53 |
| Benchmark: US stocks (SPY) | 41 | 0.4 | 3 | 2 | 4.07 | 4.41 |
| Equal weight | 41 | 0.4 | 0 | 0 | 1.9 | 1.79 |
| Markowitz | 41 | 0.4 | 2 | 1 | 2.14 | 2.34 |
| Minimum variance | 41 | 0.4 | 1 | 0 | 1.04 | 0.82 |
| Robust mean-variance | 41 | 0.4 | 1 | 0 | 0.89 | 0.8 |
