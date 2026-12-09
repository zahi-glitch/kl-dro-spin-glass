# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.61 | 5.3 | -2.51 | 0.85 | -0.82 | 38 |
| Robust mean-variance | -1.29 | 4.9 | -3 | 0.74 | -0.8 | 38 |
| Equal weight | -2.92 | 11.3 | -6.51 | 2.03 | -1.53 | 38 |
| Benchmark: 60/40 stocks/bonds | -3.01 | 13.7 | -6.07 | 2.72 | -2.53 | 38 |
| Benchmark: US stocks (SPY) | -5.97 | 24.6 | -10.77 | 4.71 | -4.41 | 38 |
| Markowitz | -9.32 | 12.8 | -12.19 | 1.27 | -1.88 | 38 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 50 | -3 | -7 | 20 |
| Robust mean-variance | 47 | 1 | -5 | 20 |
| Equal weight | 53 | 42 | 40 | 20 |
| Benchmark: 60/40 stocks/bonds | 47 | 54 | 55 | 20 |
| Markowitz | 47 | 56 | 19 | 20 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -1.03 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | -1.17 |
| Equal weight | -0.02 | -2.88 | -0.02 |
| Markowitz | -1.63 | -8.33 | 0.56 |
| Minimum variance | 1.8 | -1.68 | -0.7 |
| Robust mean-variance | 1.61 | -2.26 | -0.61 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 81.5 | 1.5 |
| Robust mean-variance | IEF | 76.5 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 59.4 | 1.9 |
| Markowitz | DBC | 50.1 | 2.3 |
| Equal weight | GLD | 11.6 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| EEM | -3.31 | -9.27 |
| SPY | -1.99 | -5.88 |
| DBC | -1.27 | -11.32 |
| LQD | 0.37 | 0.94 |
| IEF | 0.39 | 1.64 |
| EFA | 0.54 | -1.17 |
| TLT | 0.63 | 2.32 |
| VNQ | 1 | 6.18 |
| GLD | 4.23 | -8.35 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 38 | 0.4 | 2 | 1 | 2.23 | 2.53 |
| Benchmark: US stocks (SPY) | 38 | 0.4 | 2 | 2 | 3.94 | 4.41 |
| Equal weight | 38 | 0.4 | 0 | 0 | 1.87 | 1.53 |
| Markowitz | 38 | 0.4 | 1 | 1 | 2.08 | 1.88 |
| Minimum variance | 38 | 0.4 | 1 | 0 | 1.06 | 0.82 |
| Robust mean-variance | 38 | 0.4 | 1 | 0 | 0.9 | 0.8 |
