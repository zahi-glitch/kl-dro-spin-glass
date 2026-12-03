-- Did the daily risk forecasts keep their promise? A VaR 99% should be exceeded on about 1% of days.
-- Tables: risk_forecasts(as_of, for_date, strategy, var99, var99_filtered, es975_filtered,
--                        robust_es975_filtered, loss).
SELECT strategy,
       COUNT(loss)                                          AS days,
       ROUND(0.01 * COUNT(loss), 1)                         AS expected_exceptions,
       SUM(loss > var99)                                    AS exceptions_var99,
       SUM(loss > var99_filtered)                           AS exceptions_var99_filtered,
       ROUND(AVG(CASE WHEN loss IS NOT NULL THEN var99_filtered END), 2) AS average_var99_filtered_pct,
       ROUND(MAX(loss), 2)                                  AS worst_loss_pct
FROM risk_forecasts
GROUP BY strategy
ORDER BY strategy;
