
WITH target_weeks AS (
    SELECT
        sku_id,
        week_no,
        festival_label,
        weekly_units
    FROM weekly_demand
    WHERE week_no IN (95, 96)
      AND is_festive_week = 1
      AND week_no <= 144
),

sku_baselines AS (
    SELECT
        t.sku_id,
        t.week_no,
        t.festival_label,
        t.weekly_units,
        (
            SELECT COUNT(h.weekly_units)
            FROM weekly_demand AS h
            WHERE h.sku_id = t.sku_id
              AND h.week_no BETWEEN t.week_no - 12
                                AND t.week_no - 1
              AND h.is_festive_week = 0
              AND h.weekly_units IS NOT NULL
        ) AS baseline_count,
        (
            SELECT AVG(h.weekly_units)
            FROM weekly_demand AS h
            WHERE h.sku_id = t.sku_id
              AND h.week_no BETWEEN t.week_no - 12
                                AND t.week_no - 1
              AND h.is_festive_week = 0
              AND h.weekly_units IS NOT NULL
        ) AS baseline_units
    FROM target_weeks AS t
),

sku_ratios AS (
    SELECT
        b.sku_id,
        s.category,
        b.week_no,
        b.festival_label,
        b.weekly_units,
        b.baseline_units,
        b.weekly_units * 1.0 / b.baseline_units AS festive_ratio
    FROM sku_baselines AS b
    INNER JOIN sku_master AS s
        ON b.sku_id = s.sku_id
    WHERE b.baseline_count >= 4
      AND b.baseline_units > 0
)

SELECT
    week_no,
    festival_label,
    category,
    COUNT(*) AS qualifying_skus,
    ROUND(SUM(weekly_units), 2) AS category_week_units,
    ROUND(AVG(baseline_units), 2) AS average_sku_baseline,
    ROUND(AVG(festive_ratio), 4) AS corrected_uplift
FROM sku_ratios
GROUP BY
    week_no,
    festival_label,
    category
ORDER BY
    week_no,
    category;
