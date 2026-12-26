
WITH sku_baselines AS (
    SELECT
        sku_id,
        AVG(weekly_units) AS baseline_units
    FROM weekly_demand
    WHERE week_no BETWEEN 83 AND 94
      AND is_festive_week = 0
    GROUP BY sku_id
    HAVING COUNT(weekly_units) >= 4
),

diwali_demand AS (
    SELECT
        sku_id,
        weekly_units AS diwali_units
    FROM weekly_demand
    WHERE week_no = 95
      AND festival_label = 'Diwali run-up'
),

sku_ratios AS (
    SELECT
        d.sku_id,
        s.category,
        d.diwali_units,
        b.baseline_units,
        d.diwali_units / b.baseline_units AS festive_ratio
    FROM diwali_demand d
    INNER JOIN sku_baselines b
        ON d.sku_id = b.sku_id
    INNER JOIN sku_master s
        ON d.sku_id = s.sku_id
)

SELECT
    category,
    ROUND(AVG(festive_ratio), 2) AS corrected_uplift
FROM sku_ratios
GROUP BY category
ORDER BY category;
