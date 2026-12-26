# D2: AI-Generated SQL Draft Audit

## 1. Audit Purpose

This audit evaluates the supplied AI-generated SQL query for festive demand analysis. It identifies defects in data cleaning, weekly demand calculation, SKU-level baseline construction, festive-week handling, and festival-week identification.

The original query was executed on the raw tables. Its results are compared with a corrected query executed on the cleaned `weekly_demand` table.

## 2. Original AI-Generated SQL Draft

The following is the supplied AI draft, retained without modification:

```sql
WITH wk AS (
    SELECT
        s.category,
        c.week_no,
        SUM(d.units_sold) AS units
    FROM raw_daily_sales d
    INNER JOIN sku_master s
        ON d.sku_id = s.sku_id
    INNER JOIN calendar c
        ON d.sale_date = c.date
    GROUP BY
        s.category,
        c.week_no
),
base AS (
    SELECT
        category,
        AVG(units) AS base_units
    FROM wk
    WHERE week_no BETWEEN 83 AND 94
    GROUP BY category
)
SELECT
    w.category,
    w.units AS diwali_week_units,
    ROUND(b.base_units, 0) AS base_units,
    ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w
INNER JOIN base b
    ON w.category = b.category
WHERE w.week_no = 95
ORDER BY w.category;
```

## 3. Defects Identified in the AI Draft

| No. | Defect | Evidence from the Project | Correction |
|---|---|---|---|
| 1 | Uses raw data without cleaning | Raw daily sales contain 30,374 rows, including 50 exact duplicate rows. The cleaned dataset contains 30,324 rows. | Run the cleaning process before calculating weekly demand. |
| 2 | Does not normalize SKU identifiers | 96 distinct raw SKU ID variations correspond to 33 normalized SKUs. | Strip surrounding spaces and convert SKU identifiers to uppercase before joining and grouping. |
| 3 | Does not handle invalid sales quantities | 12 `units_sold` values greater than 1,000 were identified as invalid and set to blank during cleaning. | Apply the specified invalid-quantity cleaning rule before weekly aggregation. |
| 4 | Uses the wrong weekly demand formula | The draft uses `SUM(d.units_sold)`. Project definition R1 requires `7 × AVG(non-blank daily units_sold)` for each SKU-week. | Use the cleaned weekly demand table generated with the R1 formula. |
| 5 | Aggregates by category before calculating SKU-level ratios | The `wk` CTE groups directly by category and week, losing individual SKU demand patterns. | Calculate each SKU's baseline and festive ratio first, then average qualifying SKU ratios by category and festival. |
| 6 | Does not construct the required rolling non-festive baseline | The draft averages category totals for weeks 83–94. It does not calculate a separate baseline for each SKU or exclude festive weeks from that baseline. | For each target week W, use the preceding 12 weeks, exclude festive weeks, and calculate the baseline separately for each SKU. |
| 7 | Does not enforce the minimum baseline-observation rule | The draft does not check whether an SKU has at least four valid non-festive observations in its baseline window. | Include only SKUs with at least four valid non-festive weekly observations and a positive baseline. |
| 8 | Misidentifies the festival week | The query labels week 95's output as `diwali_week_units`, but the calendar identifies week 95 as **Diwali run-up**. Week 96 is the actual **Diwali** week. | Use the `festival_label` from the calendar and analyse week 95 and week 96 separately. |

**Missing-value handling note:** The supplied query uses `SUM()`, which ignores SQL `NULL` values. Therefore, this audit does not classify it as replacing missing demand with zero. The 254 blank `units_sold` values are preserved as missing during cleaning rather than converted to zero.

## 4. Corrected SQL Query

The corrected query uses the cleaned `weekly_demand` table. It calculates the preceding 12-week non-festive baseline separately for every SKU and target week, requires at least four valid observations, and averages SKU-level festive ratios by category.

It evaluates both week 95 (Diwali run-up) and week 96 (Diwali). Both weeks are historical observations before the project's forecast origin of week 144.

```sql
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
```

### 4.1 Improvements in the Corrected Query

- Uses cleaned weekly demand instead of raw daily sales.
- Preserves individual SKU-level demand calculations.
- Uses the 12 weeks immediately preceding each target week.
- Excludes festive weeks from the baseline.
- Requires at least four valid non-festive observations per SKU.
- Calculates the festive ratio separately for each qualifying SKU.
- Averages SKU-level ratios to obtain the category-level festive multiplier.
- Uses the calendar's actual festival labels and restricts historical data to week 144 or earlier.

## 5. Before-and-After Category Uplift Comparison

The original AI query was executed on raw tables for week 95. The corrected query was executed on cleaned weekly data for the same target week.

This comparison uses week 95 in both cases so that the original and corrected results refer to the same festival period: Diwali run-up.

| Category | Original AI Uplift | Corrected Uplift | Original Category Units | Corrected Category Units |
|---|---:|---:|---:|---:|
| Beverages | 1.12 | 1.0962 | 3,415.00 | 3,756.33 |
| Diyas & Decor | 1.49 | 2.2799 | 1,905.00 | 2,133.00 |
| Dry Fruits | 1.64 | 1.6635 | 1,953.00 | 1,953.00 |
| Snacks | 1.36 | 1.4423 | 4,829.00 | 5,285.00 |
| Staples | 1.02 | 1.0731 | 4,112.00 | 4,272.00 |
| Sweets | 1.48 | 1.6311 | 2,362.00 | 2,450.00 |

The original query's category units are raw aggregated values. The corrected query's category units come from cleaned weekly demand and include only qualifying SKUs. Therefore, differences in category units are expected.

The corrected query also calculates the uplift differently: it averages SKU-level festive ratios rather than dividing category-level demand by a category-level baseline. The corrected values are consequently not just a recalculation of the original formula; they follow the project's required SKU-level methodology.

### 5.1 Corrected Actual Diwali Results — Week 96

Week 96 is the actual Diwali week. Its corrected results are shown separately rather than being mixed into the week-95 comparison.

| Category | Qualifying SKUs | Category Week Units | Average SKU Baseline | Corrected Uplift |
|---|---:|---:|---:|---:|
| Beverages | 5 | 3,970.00 | 676.65 | 1.1636 |
| Diyas & Decor | 5 | 3,033.17 | 188.31 | 3.1683 |
| Dry Fruits | 5 | 2,689.00 | 236.80 | 2.2919 |
| Snacks | 5 | 6,813.17 | 736.62 | 1.8689 |
| Staples | 5 | 5,162.00 | 811.91 | 1.2561 |
| Sweets | 5 | 3,670.00 | 298.52 | 2.3962 |

Each category has five qualifying SKUs. The corrected results show the strongest Diwali uplift in Diyas & Decor (3.1683), followed by Sweets (2.3962) and Dry Fruits (2.2919).

These are historical descriptive results, not a separate forecast evaluation.

## 6. Backtesting Evidence

The project's backtesting results provide a separate evaluation of the festive-adjusted forecasting model against the baseline-only model.

| Category | Baseline-Only MAPE (%) | Festive-Adjusted MAPE (%) |
|---|---:|---:|
| Sweets | 22.10 | 7.92 |
| Dry Fruits | 18.59 | 10.10 |
| Diyas & Decor | 20.11 | 10.07 |
| Snacks | 16.27 | 8.70 |
| Beverages | 11.05 | 7.93 |
| Staples | 9.21 | 8.17 |

Overall mean APE was **16.22%** for the baseline-only model and **8.81%** for the festive-adjusted model. The festive-adjusted model had lower mean APE in all six categories.

This backtesting comparison is separate from the week-95 before-and-after SQL uplift comparison above. It evaluates forecast accuracy across the project's backtesting origins rather than comparing two SQL query outputs.

## 7. Overall Audit Conclusion

The supplied AI query provides a simple category-level comparison, but it does not follow the project's required SKU-level demand and festive-baseline methodology. Its main limitations are the use of raw data, incorrect weekly aggregation, early category aggregation, lack of non-festive baseline filtering, and missing minimum-observation checks.

The corrected SQL follows the project's baseline and festive-ratio rules and distinguishes Diwali run-up (week 95) from Diwali (week 96). The corrected query produced 12 category-week rows, with five qualifying SKUs in each category for both weeks.

The separate backtesting results also show that the festive-adjusted model achieved a lower overall mean APE than the baseline-only model. Together, these results support using the corrected SKU-level approach for the capstone's festive demand analysis.
