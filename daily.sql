WITH ranked AS (
 SELECT day, hour, mw,
 ROW_NUMBER() OVER (PARTITION BY day ORDER BY mw DESC,hour) AS r
 FROM meter
)
SELECT day, SUM(mw)/1000.0 AS gwh, MAX(mw) AS peak_mw,
 MAX(CASE WHEN r=1 THEN hour END) AS peak_hour
FROM ranked GROUP BY day ORDER BY day;
