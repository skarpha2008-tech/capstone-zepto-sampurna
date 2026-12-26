
SELECT
    sku_id,
    COUNT(weekly_units) AS n_weeks
FROM weekly_demand
WHERE week_no BETWEEN 133 AND 144
  AND is_festive_week = 0
GROUP BY sku_id
HAVING COUNT(weekly_units) < 4
ORDER BY sku_id;
