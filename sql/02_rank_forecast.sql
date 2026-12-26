
WITH sku_totals AS (
    SELECT
        f.sku_id,
        s.category,
        SUM(f.value_inr) AS four_week_value
    FROM forecast_next4w f
    INNER JOIN sku_master s
        ON f.sku_id = s.sku_id
    GROUP BY
        f.sku_id,
        s.category
),

category_totals AS (
    SELECT
        category,
        SUM(four_week_value) AS category_value
    FROM sku_totals
    GROUP BY category
),

ranked_skus AS (
    SELECT
        st.sku_id,
        st.category,
        ROUND(st.four_week_value, 2) AS four_week_value,
        ROUND(
            100.0 * st.four_week_value / ct.category_value,
            2
        ) AS category_share_percent,
        ROW_NUMBER() OVER (
            PARTITION BY st.category
            ORDER BY st.four_week_value DESC
        ) AS category_rank
    FROM sku_totals st
    INNER JOIN category_totals ct
        ON st.category = ct.category
)

SELECT
    category,
    category_rank,
    sku_id,
    four_week_value,
    category_share_percent
FROM ranked_skus
WHERE category_rank <= 3
ORDER BY category, category_rank;
