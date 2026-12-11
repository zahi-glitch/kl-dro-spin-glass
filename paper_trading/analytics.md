# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | 0 | 5 | -2.51 | 0.85 | -0.82 | 40 |
| Robust mean-variance | -0.8 | 4.8 | -3 | 0.74 | -0.8 | 40 |
| Equal weight | -3.85 | 12 | -6.51 | 2.03 | -1.79 | 40 |
| Benchmark: 60/40 stocks/bonds | -4.26 | 14 | -6.07 | 2.72 | -2.53 | 40 |
| Benchmark: US stocks (SPY) | -8.68 | 25 | -10.77 | 4.71 | -4.41 | 40 |
| Markowitz | -10.99 | 13.7 | -12.19 | 1.27 | -2.34 | 40 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 53 | -2 | -3 | 21 |
| Robust mean-variance | 50 | 2 | -1 | 21 |
| Equal weight | 55 | 44 | 45 | 21 |
| Benchmark: 60/40 stocks/bonds | 50 | 54 | 57 | 21 |
| Markowitz | 50 | 58 | 21 | 21 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -2.31 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | -4.01 |
| Equal weight | -0.02 | -2.88 | -0.98 |
| Markowitz | -1.63 | -8.33 | -1.29 |
| Minimum variance | 1.8 | -1.68 | -0.09 |
| Robust mean-variance | 1.61 | -2.26 | -0.12 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 81.9 | 1.4 |
| Robust mean-variance | IEF | 77.2 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 58.5 | 1.9 |
| Markowitz | DBC | 50.7 | 2.3 |
| Equal weight | GLD | 11.5 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| EEM | -5.86 | -11.48 |
| SPY | -4.83 | -8.59 |
| EFA | -3.44 | -4.14 |
| DBC | -2.17 | -12.01 |
| GLD | -1.37 | -10.07 |
| VNQ | -1.35 | 4.52 |
| LQD | 0.76 | 1.88 |
| IEF | 1.25 | 2.71 |
| TLT | 2.1 | 4.22 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 40 | 0.4 | 2 | 1 | 2.26 | 2.53 |
| Benchmark: US stocks (SPY) | 40 | 0.4 | 3 | 2 | 4.02 | 4.41 |
| Equal weight | 40 | 0.4 | 0 | 0 | 1.89 | 1.79 |
| Markowitz | 40 | 0.4 | 2 | 1 | 2.11 | 2.34 |
| Minimum variance | 40 | 0.4 | 1 | 0 | 1.04 | 0.82 |
| Robust mean-variance | 40 | 0.4 | 1 | 0 | 0.89 | 0.8 |
