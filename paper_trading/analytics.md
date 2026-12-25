# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.59 | 4.7 | -2.51 | 0.85 | -0.82 | 50 |
| Benchmark: 60/40 stocks/bonds | -1.34 | 13.5 | -6.07 | 2.72 | -2.53 | 50 |
| Robust mean-variance | -1.42 | 4.5 | -3 | 0.74 | -0.8 | 50 |
| Equal weight | -3.16 | 11.2 | -6.51 | 2.03 | -1.79 | 50 |
| Benchmark: US stocks (SPY) | -3.6 | 24.5 | -10.93 | 4.71 | -4.41 | 50 |
| Markowitz | -11.41 | 13.7 | -13.67 | 1.99 | -2.34 | 50 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 48 | -3 | -5 | 24 |
| Robust mean-variance | 46 | 1 | -4 | 24 |
| Equal weight | 50 | 43 | 37 | 24 |
| Benchmark: 60/40 stocks/bonds | 46 | 54 | 56 | 24 |
| Markowitz | 46 | 57 | 18 | 24 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | 0.67 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | 1.33 |
| Equal weight | -0.02 | -2.88 | -0.27 |
| Markowitz | -1.63 | -8.33 | -1.76 |
| Minimum variance | 1.8 | -1.68 | -0.68 |
| Robust mean-variance | 1.61 | -2.26 | -0.74 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 82 | 1.4 |
| Robust mean-variance | IEF | 77.3 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 60 | 1.9 |
| Markowitz | DBC | 49.2 | 2.3 |
| Equal weight | VNQ | 11.6 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| DBC | -3.05 | -15.04 |
| GLD | -1.99 | -11.58 |
| EEM | -0.73 | -10.06 |
| TLT | -0.73 | 2.23 |
| IEF | -0.12 | 2.2 |
| LQD | 0.05 | 1.64 |
| VNQ | 3.07 | 9.42 |
| SPY | 3.27 | -3.5 |
| EFA | 3.37 | -1.47 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 50 | 0.5 | 2 | 1 | 2.42 | 2.53 |
| Benchmark: US stocks (SPY) | 50 | 0.5 | 3 | 2 | 4.39 | 4.41 |
| Equal weight | 50 | 0.5 | 0 | 0 | 1.96 | 1.79 |
| Markowitz | 50 | 0.5 | 2 | 1 | 2.31 | 2.34 |
| Minimum variance | 50 | 0.5 | 1 | 0 | 1.01 | 0.82 |
| Robust mean-variance | 50 | 0.5 | 1 | 0 | 0.87 | 0.8 |
