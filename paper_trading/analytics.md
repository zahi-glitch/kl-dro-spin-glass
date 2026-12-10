# Analytics

Questions about the virtual portfolios, answered in SQL on the robot's records (`src/evaria/analytics.py` loads them into SQLite; the queries are in [`sql/`](../sql)). Updated automatically on weekdays. Educational, no real money.

## Performance since the start

*How much has each portfolio made or lost, how bumpy was the ride, and how deep was the worst fall?* ([`performance.sql`](../sql/performance.sql))

| strategy | total return pct | annual volatility pct | max drawdown pct | best day pct | worst day pct | trading days |
|---|---|---|---|---|---|---|
| Minimum variance | 0.11 | 5.1 | -2.51 | 0.85 | -0.82 | 39 |
| Robust mean-variance | -0.59 | 4.8 | -3 | 0.74 | -0.8 | 39 |
| Equal weight | -2.1 | 11.3 | -6.51 | 2.03 | -1.53 | 39 |
| Benchmark: 60/40 stocks/bonds | -2.68 | 13.6 | -6.07 | 2.72 | -2.53 | 39 |
| Benchmark: US stocks (SPY) | -5.92 | 24.3 | -10.77 | 4.71 | -4.41 | 39 |
| Markowitz | -8.86 | 12.8 | -12.19 | 1.27 | -1.88 | 39 |

## Behaviour against the US stock market

*On the market's bad days, how much of the fall does each portfolio take on, and on its good days, how much of the rise?* ([`vs_market.sql`](../sql/vs_market.sql))

| strategy | days beating market pct | downside capture pct | upside capture pct | market down days |
|---|---|---|---|---|
| Minimum variance | 51 | -3 | -3 | 20 |
| Robust mean-variance | 49 | 1 | -1 | 20 |
| Equal weight | 54 | 42 | 45 | 20 |
| Benchmark: 60/40 stocks/bonds | 49 | 54 | 57 | 20 |
| Markowitz | 49 | 56 | 21 | 20 |

## Monthly returns (%)

*Month by month, which portfolio did better?* ([`monthly_returns.sql`](../sql/monthly_returns.sql))

| strategy | 2026-10 | 2026-11 | 2026-12 |
|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | -0.27 | -1.73 | -0.7 |
| Benchmark: US stocks (SPY) | -1.9 | -3.02 | -1.11 |
| Equal weight | -0.02 | -2.88 | 0.82 |
| Markowitz | -1.63 | -8.33 | 1.07 |
| Minimum variance | 1.8 | -1.68 | 0.02 |
| Robust mean-variance | 1.61 | -2.26 | 0.09 |

## Concentration today

*How diversified is each portfolio really? (Effective holdings: 9 = spread evenly over the 9 funds.)* ([`concentration.sql`](../sql/concentration.sql))

| strategy | largest holding | largest weight pct | effective holdings |
|---|---|---|---|
| Benchmark: US stocks (SPY) | SPY | 100 | 1 |
| Minimum variance | IEF | 81.6 | 1.5 |
| Robust mean-variance | IEF | 76.9 | 1.6 |
| Benchmark: 60/40 stocks/bonds | SPY | 59.3 | 1.9 |
| Markowitz | DBC | 50.2 | 2.3 |
| Equal weight | GLD | 11.8 | 9 |

## What moved

*Which funds drove the results this week and since the start?* ([`fund_moves.sql`](../sql/fund_moves.sql))

| ticker | last 5 days pct | since start pct |
|---|---|---|
| SPY | -1.91 | -5.83 |
| EEM | -1.6 | -8.37 |
| DBC | -1.56 | -10.75 |
| EFA | -0.06 | -0.92 |
| LQD | 0.73 | 1.79 |
| VNQ | 0.9 | 6.56 |
| IEF | 0.94 | 2.42 |
| TLT | 1.59 | 3.61 |
| GLD | 5.16 | -6.19 |

## Risk forecasts against reality

*How often was each portfolio's daily VaR 99% exceeded, against the 1% promised?* ([`risk_exceptions.sql`](../sql/risk_exceptions.sql))

| strategy | days | expected exceptions | exceptions var99 | exceptions var99 filtered | average var99 filtered pct | worst loss pct |
|---|---|---|---|---|---|---|
| Benchmark: 60/40 stocks/bonds | 39 | 0.4 | 2 | 1 | 2.25 | 2.53 |
| Benchmark: US stocks (SPY) | 39 | 0.4 | 2 | 2 | 3.98 | 4.41 |
| Equal weight | 39 | 0.4 | 0 | 0 | 1.88 | 1.53 |
| Markowitz | 39 | 0.4 | 1 | 1 | 2.1 | 1.88 |
| Minimum variance | 39 | 0.4 | 1 | 0 | 1.05 | 0.82 |
| Robust mean-variance | 39 | 0.4 | 1 | 0 | 0.89 | 0.8 |
