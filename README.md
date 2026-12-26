# Zepto - SKU-Level Demand Forecasting

## 1. Project Overview

This project forecasts SKU-level demand for one synthetic Zepto dark-store cluster in Mumbai. It uses historical daily sales, festive calendar information and SKU-level pricing to generate four-week demand forecasts.

The project includes:

- Synthetic data generation and data cleaning
- Weekly demand aggregation using SQL
- SKU-level demand forecasting
- Category-level festive demand adjustment
- Rolling-origin backtesting
- Forecast uncertainty estimation
- Cold-start forecasting for newly launched SKUs
- SQL-based category and SKU ranking

## 2. Dataset Information

| Parameter | Details |
|---|---|
| Historical period | 2 January 2023 – 5 October 2025 |
| Forecast period | 6 October – 2 November 2025 |
| Forecast origin | Week 144 |
| Forecast horizon | 4 weeks |
| Total SKUs | 33 |
| Established SKUs | 30 |
| Cold-start SKUs | 3 |
| Store cluster | One synthetic Mumbai dark-store cluster |
| Currency | Indian Rupees (INR) |

## 3. Project Structure

```text
capstone-zepto-sampurna/
├── ai/
│   ├── prompt_library.md
│   └── draft_audit.md
├── data/
│   ├── raw_daily_sales.csv
│   ├── sku_master.csv
│   ├── calendar.csv
│   ├── clean_daily_sales.csv
│   └── weekly_demand.csv
├── docs/
│   └── decision_memo.md
├── outputs/
│   ├── forecast_next4w.csv
│   ├── backtest.csv
│   ├── top3_skus_by_category.csv
│   ├── cold_start_skus.csv
│   ├── forecast_cold_start.csv
│   └── cold_start_intervals.csv
├── sql/
│   ├── 01_weekly_demand.sql
│   ├── 02_rank_forecast.sql
│   └── 03_cold_start.sql
├── generate_data.py
├── clean_data.py
├── forecast.py
├── backtest.py
├── cold_start.py
├── run_sql.py
├── README.md
├── AI_LOG.md
└── requirements.txt
```

## 4. Data Pipeline

### 4.1 Data Generation

The supplied `generate_data.py` script generates synthetic daily sales data, SKU master data and a calendar containing festive information.

The dataset uses random seed 2608.

Generated files:

- `data/raw_daily_sales.csv`
- `data/sku_master.csv`
- `data/calendar.csv`

### 4.2 Data Cleaning

The `clean_data.py` script performs the following cleaning operations in the required order:

1. Removes exact duplicate rows.
2. Strips spaces from SKU IDs and converts them to uppercase.
3. Converts selling-price text into whole-number INR values.
4. Sets `units_sold` values greater than 1,000 to blank.
5. Preserves other missing sales quantities as blank rather than replacing them with zero.

**A1 and A3: Data Quality Results**

| Cleaning Rule | Result | Proof |
|---|---:|---|
| Initial daily sales rows | 30,374 | Raw row count |
| Exact duplicates removed | 50 | Duplicate count |
| Distinct raw SKU ID variants | 96 | Raw distinct ID count |
| Valid SKUs after normalization | 33 | Clean distinct SKU count |
| Original missing units | 242 | Missing-value count before rule 4 |
| Units above 1,000 set to blank | 12 | Invalid quantity count |
| Final missing units | 254 | Missing-value count after cleaning |
| Missing prices | 0 | Clean price check |
| Final cleaned rows | 30,324 | Clean row count |

Missing sales quantities are preserved because a blank represents an unavailable observation, not confirmed zero demand. Replacing blanks with zero would invent sales information and could underestimate demand.

Output: `data/clean_daily_sales.csv`

### 4.3 Weekly Demand Aggregation

SQL joins the cleaned daily sales data with the calendar using the sale date.

Weekly demand follows the official R1 definition:

`weekly_units = 7 × AVG(non-blank daily units_sold)`

The aggregation groups records by SKU and week and retains the weekly calendar information and SKU price.

Output: `data/weekly_demand.csv`

**Weekly Dataset Validation**

| Metric | Result |
|---|---:|
| Total weekly records | 4,332 |
| Unique SKUs | 33 |
| Duplicate SKU-week combinations | 0 |
| Established SKUs | 30 |
| Weeks per established SKU | 144 |
| Cold-start SKUs | 3 |
| Weeks per cold-start SKU | 4 |

## 5. Forecasting Methodology

### 5.1 Main Forecast Model

The main model forecasts demand for 30 established SKUs over four weeks.

**Baseline demand (R2)**

For a forecast week W, the baseline is the mean weekly demand from non-festive weeks among the previous 12 weeks (W-12 to W-1).

A SKU qualifies only when at least four non-festive observations are available. SKUs that do not qualify are excluded from the main forecast and handled separately as cold-start SKUs.

**Festive ratio (R3)**

For each qualifying SKU and festive week:

`Festive Ratio = Weekly Units / Baseline Units`

**Festive multiplier (R4)**

The category-level festive multiplier is calculated as the mean festive ratio for the relevant category and festival, using only historical festive observations available up to the forecast origin.

No future observations are used.

**Forecast calculation (R5)**

`Forecast Units = Baseline Units × Festive Multiplier`

For non-festive weeks, the multiplier is 1.0.

`Forecast Value = Forecast Units × Price in INR`

The main forecast contains 120 records (30 SKUs × 4 weeks).

### 5.2 Rolling-Origin Backtesting

The model is evaluated using three historical forecast origins:

- Week 94
- Week 113
- Week 134

At each origin, the model generates a four-week forecast and compares it with actual weekly demand.

The festive-adjusted model is compared with a baseline-only forecast.

Mean Absolute Percentage Error (MAPE) is used for evaluation.

**C2: Overall Forecast Accuracy**

| Model | Mean APE (%) |
|---|---:|
| Festive-adjusted model | 8.81 |
| Baseline-only model | 16.22 |

**Festive vs Non-Festive Accuracy**

| Week Type | Festive-Adjusted (%) | Baseline-Only (%) |
|---|---:|---:|
| Festive | 10.39 | 28.17 |
| Non-festive | 7.69 | 7.69 |

**Accuracy by Category**

| Category | Festive-Adjusted (%) | Baseline-Only (%) |
|---|---:|---:|
| Sweets | 7.92 | 22.10 |
| Dry Fruits | 10.10 | 18.59 |
| Diyas & Decor | 10.07 | 20.11 |
| Snacks | 8.70 | 16.27 |
| Beverages | 7.93 | 11.05 |
| Staples | 8.17 | 9.21 |

The festive-adjusted model performs better overall, particularly during festive periods. Non-festive performance is unchanged because the festive multiplier is 1.0 for those weeks.

Output: `outputs/backtest.csv`

### 5.3 Forecast Error and Uncertainty Estimation

Relative forecast error is calculated over the 360 backtest records:

`e = (Actual - Forecast) / Forecast`

The error distribution gives:

| Statistic | Result |
|---|---:|
| Mean relative error (μ) | 1.92% |
| Standard deviation (s) | 11.15% |
| Errors within μ ± 1s | 66.94% |
| Errors within μ ± 2s | 96.94% |
| Historical actuals inside the forecast band | 96.67% |

The empirical proportions are close to the approximate 68% and 95% expectations.

The forecast band is calculated as:

`Lower Bound = Forecast × (1 + μ - 1.96 × s)`

`Upper Bound = Forecast × (1 + μ + 1.96 × s)`

The historical backtest coverage is 96.67%. This is an empirical estimate and does not guarantee future coverage.

### 5.4 Drift Monitoring

Monitoring thresholds are set at 1.5 times the corresponding backtested MAPE.

| Monitoring Metric | Baseline MAPE | Alert Threshold |
|---|---:|---:|
| Overall MAPE | 8.81% | 13.22% |
| Festive MAPE | 10.39% | 15.59% |
| Sweets MAPE | 7.92% | 11.88% |
| Dry Fruits MAPE | 10.10% | 15.15% |
| Diyas & Decor MAPE | 10.07% | 15.10% |
| Snacks MAPE | 8.70% | 13.06% |
| Beverages MAPE | 7.93% | 11.89% |
| Staples MAPE | 8.17% | 12.25% |

These thresholds can be used to flag possible deterioration when new actual sales data becomes available.

## 6. Main Forecast Results

The main forecast covers 30 established SKUs for weeks 145–148.

**Four-Week Forecast Summary**

| Metric | Result |
|---|---:|
| Forecast records | 120 |
| Total forecast units | 87,707.23 |
| Total forecast value | ₹34,970,763.31 |

**Weekly Forecast Summary**

| Week | Week Start | Forecast Units | Forecast Value (INR) |
|---|---|---:|---:|
| 145 | 6 October 2025 | 17,603.73 | 6,908,890.52 |
| 146 | 13 October 2025 | 23,751.02 | 9,592,994.66 |
| 147 | 20 October 2025 | 29,851.68 | 12,222,899.36 |
| 148 | 27 October 2025 | 16,500.80 | 6,245,978.77 |

Week 147, labelled Diwali, has the highest forecast demand.

**Forecast Uncertainty Bounds**

| Metric | Lower Bound | Upper Bound |
|---|---:|---:|
| Forecast units | 70,224.76 | 108,558.26 |
| Forecast value (INR) | ₹28,000,125.88 | ₹43,284,518.58 |

These bounds apply only to the 30 established SKUs.

Output: `outputs/forecast_next4w.csv`

## 7. SQL Analysis

SQL is used to rank the top three SKUs in each category by total four-week forecast value. A window function calculates each SKU's share of its category's total forecast value.

**Top Three SKUs by Category**

| Category | Rank | SKU ID | Four-Week Value (INR) | Category Share (%) |
|---|---:|---|---:|---:|
| Beverages | 1 | SKU025 | 1,009,204.85 | 30.52 |
| Beverages | 2 | SKU024 | 860,388.74 | 26.02 |
| Beverages | 3 | SKU022 | 760,680.77 | 23.00 |
| Diyas & Decor | 1 | SKU012 | 1,070,670.31 | 37.12 |
| Diyas & Decor | 2 | SKU011 | 878,182.87 | 30.45 |
| Diyas & Decor | 3 | SKU015 | 363,876.34 | 12.62 |
| Dry Fruits | 1 | SKU006 | 1,938,768.07 | 24.49 |
| Dry Fruits | 2 | SKU007 | 1,894,293.36 | 23.93 |
| Dry Fruits | 3 | SKU008 | 1,609,152.36 | 20.33 |
| Snacks | 1 | SKU016 | 1,119,986.19 | 36.65 |
| Snacks | 2 | SKU020 | 591,581.14 | 19.36 |
| Snacks | 3 | SKU018 | 475,725.03 | 15.57 |
| Staples | 1 | SKU029 | 3,449,487.31 | 28.42 |
| Staples | 2 | SKU026 | 2,982,037.91 | 24.57 |
| Staples | 3 | SKU030 | 2,794,611.32 | 23.03 |
| Sweets | 1 | SKU005 | 1,582,578.83 | 27.90 |
| Sweets | 2 | SKU004 | 1,273,620.09 | 22.46 |
| Sweets | 3 | SKU002 | 1,254,076.05 | 22.11 |

Output: `outputs/top3_skus_by_category.csv`

## 8. Cold-Start Forecasting

Three newly launched SKUs (SKU031, SKU032 and SKU033) have fewer than four valid non-festive observations in weeks 133–144. Each has only two valid non-festive observations.

They are excluded from the main forecast and handled separately.

**Cold-Start Baselines**

| SKU ID | Category | Baseline Units | Price (INR) | Valid Non-Festive Weeks |
|---|---|---:|---:|---:|
| SKU031 | Sweets | 613.0 | 625 | 2 |
| SKU032 | Sweets | 505.5 | 480 | 2 |
| SKU033 | Diyas & Decor | 304.5 | 185 | 2 |

The cold-start forecast uses each SKU's own baseline and the relevant category-level festive multiplier.

**Cold-Start Forecast Summary**

| Metric | Result |
|---|---:|
| Forecast records | 12 |
| Total forecast units | 8,747.68 |
| Total forecast value | ₹4,043,766.28 |

Output: `outputs/forecast_cold_start.csv`

### 8.1 Cold-Start Baseline Intervals

Baseline intervals are calculated using:

`Baseline ± 1.96 × (Sample Standard Deviation / √n)`

Sample standard deviation uses n−1 degrees of freedom.

| SKU ID | Observations (n) | Baseline Units | Sample SD | Lower Bound | Upper Bound |
|---|---:|---:|---:|---:|---:|
| SKU031 | 2 | 613.0 | 59.40 | 530.68 | 695.32 |
| SKU032 | 2 | 505.5 | 84.15 | 388.88 | 622.12 |
| SKU033 | 2 | 304.5 | 43.13 | 244.72 | 364.28 |

These are baseline intervals, not full four-week festive forecast intervals.

### 8.2 Navratri Reality Check

The cold-start estimates are checked against actual Navratri demand in weeks 143 and 144.

| SKU ID | Week | Predicted Units | Actual Units | APE (%) |
|---|---:|---:|---:|---:|
| SKU031 | 143 | 764.78 | 886 | 13.68 |
| SKU031 | 144 | 764.78 | 718 | 6.51 |
| SKU032 | 143 | 630.66 | 804 | 21.56 |
| SKU032 | 144 | 630.66 | 791 | 20.27 |
| SKU033 | 143 | 337.40 | 409 | 17.51 |
| SKU033 | 144 | 337.40 | 370 | 8.81 |

**Judgement:** These results provide a limited reality check, not independent validation. The category-level Navratri multipliers already include weeks 143 and 144 from the 30 established SKUs.

With only two non-festive observations per new SKU, cold-start estimates are less reliable than the main forecasts. For n=2, the t multiplier is 12.71 rather than 1.96, making the corresponding intervals approximately 6.5 times wider; therefore, the current intervals are optimistic.

Output: `outputs/cold_start_intervals.csv`

## 9. Combined Forecast Summary

The main and cold-start forecasts can be viewed separately or combined for a total demand estimate.

| Metric | Combined Result |
|---|---:|
| Total SKUs | 33 |
| Total forecast units | 96,454.91 |
| Total forecast value | ₹39,014,529.59 |

The uncertainty bounds reported for the main forecast apply only to established SKUs. They are not combined uncertainty bounds for all 33 SKUs.

## 10. Model Card

### Model Purpose
Forecast weekly SKU-level demand and estimated sales value for the next four weeks for one synthetic Mumbai dark-store cluster.

### Data
- Historical period: 2 January 2023 – 5 October 2025.
- 33 SKUs: 30 established and 3 cold-start.
- Forecast period: 6 October – 2 November 2025.

### Method
1. Clean daily sales records and preserve missing units.
2. Aggregate weekly demand using seven times the average non-blank daily units.
3. Calculate non-festive baselines using the previous 12 weeks.
4. Estimate category-level festive multipliers from historical ratios.
5. Generate four-week forecasts and estimate uncertainty using backtesting errors.

### Performance
- Overall mean APE: 8.81%.
- Baseline-only mean APE: 16.22%.
- Historical forecast-band coverage: 96.67%.
- Error distribution: 66.94% within one standard deviation and 96.94% within two.

### Drift Risks
- Overall MAPE above 13.22%.
- Festive MAPE above 15.59%.
- Any category MAPE above its listed threshold in Section 5.4.

### Limitations
- The data is synthetic and represents one simulated store cluster.
- Only three historical forecast origins are used for backtesting.
- Each festival has only two or three past occurrences, limiting multiplier reliability.
- Cold-start SKUs have only two valid non-festive observations each.
- Promotions, stockouts, weather and competitor activity are not modelled.

## 11. Run Order and Reproducibility

Run the following commands from the repository root directory.

Install dependencies:

```bash
pip install -r requirements.txt
```

Execute the scripts in this order:

```bash
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python backtest.py
python cold_start.py
python run_sql.py sql/02_rank_forecast.sql outputs/top3_skus_by_category.csv
python run_sql.py sql/03_cold_start.sql outputs/cold_start_skus.csv
```

The supplied `generate_data.py` and `run_sql.py` scripts are used without modification.

### Key Run Results

| Check | Expected Result |
|---|---:|
| Raw daily sales rows | 30,374 |
| Clean daily sales rows | 30,324 |
| Weekly demand rows | 4,332 |
| Main forecast rows | 120 |
| Backtest rows | 360 |
| Cold-start forecast rows | 12 |
| Top-three ranking rows | 18 |

**Main forecast:** 87,707.23 units and ₹34,970,763.31.

**Cold-start forecast:** 8,747.68 units and ₹4,043,766.28.

**Backtest overall mean APE:** 8.81% for the festive-adjusted model and 16.22% for the baseline-only model.

## 12. Conclusion

This project demonstrates an end-to-end SKU-level demand forecasting workflow using Python and SQL. It combines data cleaning, weekly demand aggregation, festive demand adjustment, rolling-origin backtesting, uncertainty estimation, SQL ranking and cold-start forecasting.

The results indicate that festive demand adjustment improves forecasting accuracy compared with the baseline-only model. The forecasts provide a structured starting point for replenishment planning while recognising the limitations of synthetic data and limited cold-start history.
