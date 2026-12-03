-- Performance of each virtual portfolio since the start: return, volatility, drawdown, best and worst day.
-- Tables: portfolio_values(date, strategy, value), run(start, capital).
WITH daily AS (
    SELECT strategy,
           date,
           value,
           value / LAG(value) OVER w - 1                                    AS ret,
           MAX(value) OVER (w ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS peak,
           ROW_NUMBER() OVER (PARTITION BY strategy ORDER BY date DESC)     AS back
    FROM portfolio_values
    WINDOW w AS (PARTITION BY strategy ORDER BY date)
)
SELECT strategy,
       ROUND(100.0 * (MAX(CASE WHEN back = 1 THEN value END) / (SELECT capital FROM run) - 1), 2)
                                                                   AS total_return_pct,
       ROUND(100.0 * SQRT(252.0 * (AVG(ret * ret) - AVG(ret) * AVG(ret)) * COUNT(ret) / (COUNT(ret) - 1)), 1)
                                                                   AS annual_volatility_pct,
       ROUND(100.0 * MIN(value / peak - 1), 2)                     AS max_drawdown_pct,
       ROUND(100.0 * MAX(ret), 2)                                  AS best_day_pct,
       ROUND(100.0 * MIN(ret), 2)                                  AS worst_day_pct,
       COUNT(ret)                                                  AS trading_days
FROM daily
GROUP BY strategy
ORDER BY total_return_pct DESC;
