
# D2: AI-Generated SQL Draft Audit

## 1. Original AI Draft Results

The original SQL draft was executed using raw daily sales data.

| Category | Original Uplift |
|---|---:|
| Beverages | 1.12 |
| Diyas & Decor | 1.49 |
| Dry Fruits | 1.64 |
| Snacks | 1.36 |
| Staples | 1.02 |
| Sweets | 1.48 |

## 2. Defects Identified and Evidence

| No. | Defect | Evidence | Correction |
|---|---|---|---|
| 1 | Raw data used without removing duplicates | 50 exact duplicate rows found in raw data. | Use cleaned weekly demand data. |
| 2 | SKU IDs are not normalized | Raw data contained 96 distinct SKU ID variations; cleaned data contains 33. | Normalize SKU IDs before analysis. |
| 3 | Missing and invalid demand values are not handled | 242 originally missing units and 12 values above 1,000 were identified. | Set invalid values to missing and exclude missing observations from averages. |
| 4 | Festive weeks included in baseline | Weeks 86, 88, 92 and 93 were festive within weeks 83–94. | Exclude festive weeks from baseline calculation. |
| 5 | Aggregation is at category level instead of SKU level | The draft groups only by category and week, losing individual SKU demand information. | Calculate each SKU's baseline and festive ratio separately. |
| 6 | Fixed baseline period | The draft uses weeks 83–94 regardless of target week. | Use a rolling 12-week window before the target week. |

## 3. Corrected SQL Approach

The corrected query uses:
- Cleaned `weekly_demand` data.
- SKU-level non-festive baselines.
- A minimum of four valid baseline observations.
- The Diwali run-up demand for week 95.
- SKU-level festive ratios before calculating category averages.

Weeks 83–94 are the correct baseline window for target week 95. For other target weeks, the window must move accordingly.

## 4. Before-and-After Comparison

| Category | Original Uplift | Corrected Uplift |
|---|---:|---:|
| Beverages | 1.12 | 1.10 |
| Diyas & Decor | 1.49 | 2.28 |
| Dry Fruits | 1.64 | 1.66 |
| Snacks | 1.36 | 1.44 |
| Staples | 1.02 | 1.07 |
| Sweets | 1.48 | 1.63 |

## 5. Interpretation

The corrected query produces different uplift values because it uses cleaned weekly data, excludes festive weeks from the baseline, and calculates SKU-level ratios before averaging by category. The largest change is in Diyas & Decor, where uplift increases from 1.49 to 2.28.

These results are specific to week 95, labelled Diwali run-up. They are an audit comparison and not the complete forecasting model's festive multipliers.
