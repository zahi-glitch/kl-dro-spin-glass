-- How concentrated each portfolio is today: its largest holding, and the effective number of holdings
-- 1 / sum(w^2) (9 for equal weights over 9 funds, 1 for everything in one fund).
-- Tables: weights(date, strategy, ticker, weight).
WITH latest AS (
    SELECT * FROM weights WHERE date = (SELECT MAX(date) FROM weights)
),
ranked AS (
    SELECT strategy, ticker, weight,
           ROW_NUMBER() OVER (PARTITION BY strategy ORDER BY weight DESC) AS rn
    FROM latest
)
SELECT l.strategy,
       r.ticker                                 AS largest_holding,
       ROUND(100.0 * r.weight, 1)               AS largest_weight_pct,
       ROUND(1.0 / SUM(l.weight * l.weight), 1) AS effective_holdings
FROM latest AS l
JOIN ranked AS r ON r.strategy = l.strategy AND r.rn = 1
GROUP BY l.strategy
ORDER BY effective_holdings;
