# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | -0.59 | 5.3 | -2.51 | 0.85 | -0.82 | 37 |
| Robust mean-variance | -1.29 | 4.9 | -3 | 0.74 | -0.8 | 37 |
| Equal weight | -2.94 | 11.5 | -6.51 | 2.03 | -1.53 | 37 |
| Benchmark: 60/40 stocks/bonds | -3.22 | 13.9 | -6.07 | 2.72 | -2.53 | 37 |
| Benchmark: US stocks (SPY) | -6.39 | 24.9 | -10.77 | 4.71 | -4.41 | 37 |
| Markowitz | -9.55 | 12.9 | -12.19 | 1.27 | -1.88 | 37 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 51 | -3 | -7 | 20 |
| Robust mean-variance | 49 | 1 | -6 | 20 |
| Equal weight | 54 | 42 | 41 | 20 |
| Benchmark: 60/40 stocks/bonds | 49 | 54 | 55 | 20 |
| Markowitz | 49 | 56 | 18 | 20 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -1.25 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | -1.61 |
| Equal weight | -0.02 | -2.88 | -0.05 |
| Markowitz | -1.63 | -8.33 | 0.3 |
| Minimum variance | 1.8 | -1.68 | -0.68 |
| Robust mean-variance | 1.61 | -2.26 | -0.61 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 81.5 | 1.5 |
| Robust mean-variance | IEF | 76.6 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 59.3 | 1.9 |
| Markowitz | DBC | 50.1 | 2.3 |
| Equal weight | GLD | 11.6 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| EEM | -2.89 | -9.88 |
| SPY | -1.61 | -6.3 |
| TLT | -1.08 | 2.64 |
| LQD | -0.73 | 0.92 |
| IEF | -0.72 | 1.75 |
| DBC | 0.2 | -11.65 |
| EFA | 1.09 | -1.2 |
| VNQ | 1.16 | 6.53 |
| GLD | 4.28 | -7.88 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 37 | 0.4 | 2 | 1 | 2.2 | 2.53 |
| Benchmark: US stocks (SPY) | 37 | 0.4 | 2 | 2 | 3.88 | 4.41 |
| Equal weight | 37 | 0.4 | 0 | 0 | 1.86 | 1.53 |
| Markowitz | 37 | 0.4 | 1 | 1 | 2.07 | 1.88 |
| Minimum variance | 37 | 0.4 | 1 | 0 | 1.06 | 0.82 |
| Robust mean-variance | 37 | 0.4 | 1 | 0 | 0.91 | 0.8 |
