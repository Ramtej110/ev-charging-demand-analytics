SELECT city,
       COUNT(*)                   AS total_sessions,
       ROUND(SUM(energy_kwh), 0)  AS total_energy_kwh,
       ROUND(AVG(energy_kwh), 2)  AS avg_energy_per_session,
       COUNT(DISTINCT station_id) AS stations
FROM sessions
GROUP BY city
ORDER BY total_energy_kwh DESC;

SELECT hour,
       COUNT(*)                  AS sessions,
       ROUND(SUM(energy_kwh), 0) AS energy_kwh
FROM sessions
GROUP BY hour
ORDER BY sessions DESC;

SELECT CASE WHEN is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
       ROUND(1.0 * COUNT(*) / COUNT(DISTINCT date), 1)          AS avg_sessions_per_day,
       ROUND(AVG(energy_kwh), 2)                                AS avg_energy_per_session
FROM sessions
GROUP BY is_weekend;

SELECT month,
       month_name,
       COUNT(*)                  AS sessions,
       ROUND(SUM(energy_kwh), 0) AS energy_kwh
FROM sessions
GROUP BY month, month_name
ORDER BY month;

SELECT connector_type,
       COUNT(*)                    AS sessions,
       ROUND(AVG(energy_kwh), 2)   AS avg_energy_kwh,
       ROUND(AVG(duration_min), 1) AS avg_duration_min
FROM sessions
GROUP BY connector_type
ORDER BY avg_energy_kwh DESC;

WITH station_util AS (
    SELECT station_id, city, location, connector_type,
           COUNT(*) AS sessions,
           ROUND(100.0 * SUM(duration_min) / (181 * 24 * 60), 2) AS utilization_pct
    FROM sessions
    GROUP BY station_id, city, location, connector_type
),
city_avg AS (
    SELECT city, AVG(utilization_pct) AS city_avg_util
    FROM station_util
    GROUP BY city
)
SELECT s.station_id, s.city, s.location, s.connector_type, s.sessions, s.utilization_pct,
       ROUND(c.city_avg_util, 2) AS city_avg_util
FROM station_util s
JOIN city_avg c ON s.city = c.city
WHERE s.utilization_pct < 0.5 * c.city_avg_util
ORDER BY s.utilization_pct;

SELECT city,
       station_id,
       location,
       ROUND(SUM(energy_kwh), 0) AS energy_kwh,
       RANK() OVER (PARTITION BY city ORDER BY SUM(energy_kwh) DESC) AS rank_in_city
FROM sessions
GROUP BY city, station_id, location
ORDER BY city, rank_in_city;

SELECT station_id, city, early_sessions, late_sessions,
       ROUND(100.0 * (late_sessions - early_sessions) / early_sessions, 1) AS growth_pct
FROM (
    SELECT station_id, city,
           SUM(CASE WHEN month IN (1, 2) THEN 1 ELSE 0 END) AS early_sessions,
           SUM(CASE WHEN month IN (5, 6) THEN 1 ELSE 0 END) AS late_sessions
    FROM sessions
    GROUP BY station_id, city
)
WHERE early_sessions >= 30
ORDER BY growth_pct DESC
LIMIT 10;
