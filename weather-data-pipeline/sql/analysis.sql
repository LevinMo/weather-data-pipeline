-- PostgreSQL and SQLite compatible. Primary key ensures one value per location and hour.
SELECT location, SUBSTR(observed_at,1,10) AS day,
       COUNT(*) AS observed_hours, AVG(temperature_c) AS avg_temp_c,
       MAX(wind_kmh) AS max_wind_kmh
FROM weather GROUP BY location,SUBSTR(observed_at,1,10) ORDER BY day,location;

-- Quality check: missing hourly records in completed UTC days
SELECT location, SUBSTR(observed_at,1,10) AS day, 24-COUNT(*) AS missing_hours
FROM weather GROUP BY location,SUBSTR(observed_at,1,10) HAVING COUNT(*) < 24;

-- Window function: compare current daily average with previous available day
WITH daily AS (SELECT location,SUBSTR(observed_at,1,10) AS day,AVG(temperature_c) AS avg_temp FROM weather GROUP BY location,SUBSTR(observed_at,1,10))
SELECT *, avg_temp-LAG(avg_temp) OVER(PARTITION BY location ORDER BY day) AS delta_c FROM daily;
