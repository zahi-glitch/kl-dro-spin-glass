-- Return of each portfolio in each calendar month, from month-end values (the first month from the capital).
-- Tables: portfolio_values(date, strategy, value), run(start, capital).
WITH month_end AS (
    SELECT strategy,
           SUBSTR(date, 1, 7) AS month,
           value,
           ROW_NUMBER() OVER (PARTITION BY strategy, SUBSTR(date, 1, 7) ORDER BY date DESC) AS rn
    FROM portfolio_values
)
SELECT strategy,
       month,
       ROUND(100.0 * (value / COALESCE(LAG(value) OVER (PARTITION BY strategy ORDER BY month),
                                       (SELECT capital FROM run)) - 1), 2) AS return_pct
FROM month_end
WHERE rn = 1
ORDER BY strategy, month;
