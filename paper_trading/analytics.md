# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.12 | 4.8 | -2.51 | 0.85 | -0.82 | 44 |
| Robust mean-variance | -1.04 | 4.6 | -3 | 0.74 | -0.8 | 44 |
| Equal weight | -4.54 | 11.5 | -6.51 | 2.03 | -1.79 | 44 |
| Benchmark: 60/40 stocks/bonds | -4.73 | 13.5 | -6.07 | 2.72 | -2.53 | 44 |
| Benchmark: US stocks (SPY) | -9.63 | 24.2 | -10.93 | 4.71 | -4.41 | 44 |
| Markowitz | -12.94 | 13.4 | -13.67 | 1.27 | -2.34 | 44 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 52 | -3 | -4 | 23 |
| Robust mean-variance | 50 | 1 | -3 | 23 |
| Equal weight | 55 | 44 | 42 | 23 |
| Benchmark: 60/40 stocks/bonds | 50 | 54 | 57 | 23 |
| Markowitz | 50 | 59 | 17 | 23 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -2.79 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | -5.02 |
| Equal weight | -0.02 | -2.88 | -1.69 |
| Markowitz | -1.63 | -8.33 | -3.46 |
| Minimum variance | 1.8 | -1.68 | -0.21 |
| Robust mean-variance | 1.61 | -2.26 | -0.37 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 82.3 | 1.4 |
| Robust mean-variance | IEF | 77.7 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 58.2 | 1.9 |
| Markowitz | DBC | 50.6 | 2.3 |
| Equal weight | TLT | 11.6 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| EFA | -5.44 | -6.31 |
| GLD | -5 | -10.88 |
| EEM | -4.01 | -12.04 |
| SPY | -3.95 | -9.54 |
| DBC | -3.77 | -14.11 |
| VNQ | -1.5 | 4.97 |
| LQD | -0.01 | 1.78 |
| IEF | 0.58 | 3.01 |
| TLT | 0.7 | 4.34 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 44 | 0.4 | 2 | 1 | 2.33 | 2.53 |
| Benchmark: US stocks (SPY) | 44 | 0.4 | 3 | 2 | 4.18 | 4.41 |
| Equal weight | 44 | 0.4 | 0 | 0 | 1.93 | 1.79 |
| Markowitz | 44 | 0.4 | 2 | 1 | 2.2 | 2.34 |
| Minimum variance | 44 | 0.4 | 1 | 0 | 1.03 | 0.82 |
| Robust mean-variance | 44 | 0.4 | 1 | 0 | 0.88 | 0.8 |
