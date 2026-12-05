# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.47 | 5.4 | -2.51 | 0.85 | -0.82 | 36 |
| Robust mean-variance | -1.13 | 5 | -3 | 0.74 | -0.8 | 36 |
| Equal weight | -2.48 | 11.6 | -6.51 | 2.03 | -1.53 | 36 |
| Benchmark: 60/40 stocks/bonds | -2.71 | 14.1 | -6.07 | 2.72 | -2.53 | 36 |
| Benchmark: US stocks (SPY) | -5.49 | 25.1 | -10.77 | 4.71 | -4.41 | 36 |
| Markowitz | -8.89 | 13 | -12.19 | 1.27 | -1.88 | 36 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 50 | -4 | -7 | 19 |
| Robust mean-variance | 47 | 0 | -6 | 19 |
| Equal weight | 53 | 42 | 41 | 19 |
| Benchmark: 60/40 stocks/bonds | 47 | 54 | 55 | 19 |
| Markowitz | 47 | 55 | 18 | 19 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -0.73 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | -0.66 |
| Equal weight | -0.02 | -2.88 | 0.43 |
| Markowitz | -1.63 | -8.33 | 1.04 |
| Minimum variance | 1.8 | -1.68 | -0.57 |
| Robust mean-variance | 1.61 | -2.26 | -0.45 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 81.4 | 1.5 |
| Robust mean-variance | IEF | 76.4 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 59.5 | 1.9 |
| Markowitz | DBC | 50.3 | 2.3 |
| Equal weight | GLD | 11.6 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| TLT | -0.94 | 2.48 |
| IEF | -0.85 | 1.65 |
| LQD | -0.73 | 0.95 |
| SPY | -0.03 | -5.4 |
| VNQ | 0.42 | 6.96 |
| DBC | 0.71 | -10.66 |
| EFA | 1.03 | -1.16 |
| EEM | 1.77 | -8.17 |
| GLD | 3.74 | -7.73 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 36 | 0.4 | 2 | 1 | 2.18 | 2.53 |
| Benchmark: US stocks (SPY) | 36 | 0.4 | 2 | 2 | 3.83 | 4.41 |
| Equal weight | 36 | 0.4 | 0 | 0 | 1.85 | 1.53 |
| Markowitz | 36 | 0.4 | 1 | 1 | 2.05 | 1.88 |
| Minimum variance | 36 | 0.4 | 1 | 0 | 1.06 | 0.82 |
| Robust mean-variance | 36 | 0.4 | 1 | 0 | 0.91 | 0.8 |
