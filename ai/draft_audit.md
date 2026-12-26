# D2: AI-Generated SQL Draft Audit

## 1. Audit Purpose

The purpose of this audit is to identify errors in an AI-generated SQL approach to SKU-level festive demand analysis and correct them using the cleaned weekly demand data.

The audit checks data quality, SKU-level aggregation, non-festive baselines, festive ratios, and the use of historical information only.

## 2. Defects Identified

| No. | Defect | Incorrect Query Pattern | Numerical Evidence | Correction |
|---|---|---|---|---|
| 1 | Raw data used without cleaning | Query reads directly from raw daily sales. | 30,374 raw rows included 50 exact duplicate rows. | Use cleaned daily sales and the cleaned weekly demand table. |
| 2 | SKU identifiers not normalized | Joins use original SKU strings. | 96 distinct raw SKU ID variants correspond to 33 normalized SKUs. | Strip spaces and convert SKU IDs to uppercase before joining. |
| 3 | Incorrect weekly aggregation | Uses `SUM(units_sold)` instead of the required weekly average calculation. | The official R1 definition requires 7 × average non-blank daily units. | Use `7.0 * AVG(units_sold)` for each SKU-week. |
| 4 | Missing demand treated as zero | Uses `COALESCE(units_sold, 0)` or otherwise replaces missing values with zero. | The cleaned dataset contains 254 blank `units_sold` values. | Preserve missing quantities and allow `AVG()` to ignore blanks. |
| 5 | Invalid sales quantities not handled | Includes all recorded quantities without applying the entry-error rule. | 12 values greater than 1,000 were identified and set to blank. | Apply the cleaning rule before weekly aggregation. |
| 6 | Category aggregation performed too early | Groups daily or weekly demand by category before calculating SKU baselines. | The dataset contains 33 individual SKUs across categories; early aggregation loses SKU-level demand patterns. | Calculate baselines and festive ratios separately for each SKU, then aggregate ratios by category and festival. |
| 7 | Fixed baseline window | Uses one fixed 12-week range for every forecast target. | A fixed window such as weeks 83–94 is not valid for every target week. | Calculate the previous 12 weeks relative to each target week. |
| 8 | Future information may be included | Uses all available festive observations without restricting the forecast origin. | Forecast origin is week 144. | Restrict historical festive observations to `week_no <= 144`. |

## 3. Corrected SQL Query

The following query uses the cleaned `weekly_demand` table and SKU category information. It calculates each SKU's non-festive baseline for the 12 weeks preceding each historical festive week, retains SKUs with at least four valid observations, and then calculates category-level festive multipliers.

```sql
WITH festive_rows AS (
    SELECT
        w.sku_id,
        s.category,
        w.week_no,
        w.festival_label,
        w.weekly_units,

        (
            SELECT COUNT(*)
            FROM weekly_demand AS h
            WHERE h.sku_id = w.sku_id
              AND h.week_no BETWEEN w.week_no - 12
                                AND w.week_no - 1
              AND h.is_festive_week = 0
              AND h.weekly_units IS NOT NULL
        ) AS non_festive_count,

        (
            SELECT AVG(h.weekly_units)
            FROM weekly_demand AS h
            WHERE h.sku_id = w.sku_id
              AND h.week_no BETWEEN w.week_no - 12
                                AND w.week_no - 1
              AND h.is_festive_week = 0
              AND h.weekly_units IS NOT NULL
        ) AS baseline_units

    FROM weekly_demand AS w
    JOIN sku_master AS s
      ON w.sku_id = s.sku_id

    WHERE w.is_festive_week = 1
      AND w.week_no <= 144
),

qualifying_ratios AS (
    SELECT
        sku_id,
        category,
        festival_label,
        week_no,
        weekly_units,
        baseline_units,
        weekly_units * 1.0 / baseline_units AS festive_ratio

    FROM festive_rows

    WHERE non_festive_count >= 4
      AND baseline_units > 0
)

SELECT
    category,
    festival_label,
    COUNT(*) AS qualifying_observations,
    AVG(festive_ratio) AS festive_multiplier

FROM qualifying_ratios

GROUP BY
    category,
    festival_label

ORDER BY
    category,
    festival_label;
```

### 3.1 Why the Corrected Query Is Better

- It uses cleaned weekly demand rather than uncleaned daily records.
- It preserves SKU-level calculations before category aggregation.
- It calculates the baseline using only the preceding 12 weeks.
- It excludes festive weeks from baseline calculations.
- It requires at least four valid non-festive observations.
- It uses only historical observations up to forecast origin 144.
- It calculates the category-level festive multiplier as the average of qualifying SKU-level festive ratios.

## 4. Before-and-After Forecast Comparison

The corrected festive-adjusted model was evaluated against the baseline-only model using the three specified backtesting origins: weeks 94, 113 and 134.

The following comparison uses the category-level mean APE values from `outputs/backtest.csv`.

| Category | Before: Baseline-Only MAPE (%) | After: Festive-Adjusted MAPE (%) | Error Reduction (%) |
|---|---:|---:|---:|
| Sweets | 22.10 | 7.92 | 64.16 |
| Dry Fruits | 18.59 | 10.10 | 45.69 |
| Diyas & Decor | 20.11 | 10.07 | 49.93 |
| Snacks | 16.27 | 8.70 | 46.51 |
| Beverages | 11.05 | 7.93 | 28.30 |
| Staples | 9.21 | 8.17 | 11.34 |

Error reduction is calculated as:

`((Baseline-only MAPE - Festive-adjusted MAPE) / Baseline-only MAPE) × 100`

### 4.1 Explanation of Improvement

The festive-adjusted model reduces mean APE in all six categories compared with the baseline-only model.

The largest reduction occurs in Sweets (64.16%), followed by Diyas & Decor (49.93%). These improvements indicate that category-level festive adjustments help capture demand increases that a non-festive baseline alone does not represent.

Staples shows a smaller reduction of 11.34%, suggesting that festive adjustment has a more limited effect in this category.

These comparisons measure forecast error reduction in the backtest; they do not establish that festive events are the only cause of demand changes.

## 5. Overall Audit Conclusion

The audit identified data-quality, aggregation, baseline, and historical-data restrictions that are important for reliable SKU-level festive forecasting.

The corrected SQL follows the project's weekly demand and festive multiplier definitions. The backtesting comparison shows an overall mean APE of 8.81% for the festive-adjusted model, compared with 16.22% for the baseline-only model.

The corrected approach is more suitable for the project because it preserves SKU-level demand information, applies the required non-festive baseline rules, and avoids using observations after the forecast origin.

