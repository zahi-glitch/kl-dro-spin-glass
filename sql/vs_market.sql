-- How each portfolio moves with the US stock market (SPY): how often it beats it, and how much of the
-- market's average fall (downside capture) and rise (upside capture) it takes on.
-- 100% = moves like the market; 30% downside capture = loses 30% as much on the market's bad days.
-- Tables: portfolio_values(date, strategy, value).
WITH daily AS (
    SELECT strategy, date,
           value / LAG(value) OVER (PARTITION BY strategy ORDER BY date) - 1 AS ret
    FROM portfolio_values
),
market AS (
    SELECT date, ret AS mkt FROM daily WHERE strategy = 'Benchmark: US stocks (SPY)'
)
SELECT d.strategy,
       ROUND(100.0 * AVG(d.ret > m.mkt), 0)                                                   AS days_beating_market_pct,
       ROUND(100.0 * AVG(CASE WHEN m.mkt < 0 THEN d.ret END) / AVG(CASE WHEN m.mkt < 0 THEN m.mkt END), 0)
                                                                                               AS downside_capture_pct,
       ROUND(100.0 * AVG(CASE WHEN m.mkt > 0 THEN d.ret END) / AVG(CASE WHEN m.mkt > 0 THEN m.mkt END), 0)
                                                                                               AS upside_capture_pct,
       SUM(m.mkt < 0)                                                                          AS market_down_days
FROM daily AS d
JOIN market AS m USING (date)
WHERE d.ret IS NOT NULL AND m.mkt IS NOT NULL AND d.strategy <> 'Benchmark: US stocks (SPY)'
GROUP BY d.strategy
ORDER BY downside_capture_pct;
