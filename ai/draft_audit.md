# D2: AI-Generated SQL Draft Audit

## 1. Audit Purpose

The original AI-generated SQL draft was reviewed to identify data-quality and calculation errors in festive demand analysis.

The audit used the raw daily sales data, cleaned weekly demand data, SKU master, and festive calendar.

## 2. Defects Identified

| No. | Defect | Incorrect Query Pattern | Evidence | Correction |
|---|---|---|---|---|
| 1 | Raw data used without cleaning | Query reads directly from raw daily sales. | 50 exact duplicate rows were found. | Use cleaned data. |
| 2 | SKU identifiers not normalized | Joins use original SKU strings. | 96 raw SKU ID variations reduced to 33 normalized SKUs. | Strip spaces and convert IDs to uppercase. |
| 3 | Missing and invalid demand not handled | Missing values are treated as valid demand or zero. | 242 original missing values and 12 values above 1,000 were identified. | Preserve blanks and set invalid values to missing. |
| 4 | Festive weeks included in baseline | Baseline includes all weeks without filtering festive flags. | Weeks 86, 88, 92 and 93 were festive within weeks 83–94. | Filter to non-festive weeks. |
| 5 | Category-level aggregation too early | Query groups demand by category and week. | Individual SKU demand is lost before calculating ratios. | Calculate baselines and ratios separately for each SKU. |
| 6 | Fixed baseline period | Query uses weeks 83–94 for every target week. | This window is valid only for target week 95. | Use the previous 12 weeks relative to each target week. |

## 3. Example of the Incorrect Calculation Pattern

The following simplified pattern illustrates the aggregation problem:

```sql
SELECT
    category,
    week_no,
    AVG(units_sold) AS average_demand
FROM raw_daily_sales
GROUP BY category, week_no;
