-- What moved: the return of each fund over the last 5 trading days and since the start.
-- Tables: prices(date, ticker, close), run(start, capital).
WITH p AS (
    SELECT ticker, date, close,
           ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY date DESC) AS back
    FROM prices
    WHERE date >= (SELECT start FROM run)
)
SELECT ticker,
       ROUND(100.0 * (MAX(CASE WHEN back = 1 THEN close END) / MAX(CASE WHEN back = 6 THEN close END) - 1), 2)
                                                                                AS last_5_days_pct,
       ROUND(100.0 * (MAX(CASE WHEN back = 1 THEN close END)
                      / MAX(CASE WHEN date = (SELECT start FROM run) THEN close END) - 1), 2)
                                                                                AS since_start_pct
FROM p
GROUP BY ticker
ORDER BY last_5_days_pct;
