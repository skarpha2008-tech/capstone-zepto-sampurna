# Zepto – SKU-Level Demand Forecasting Model

## 1. Project Overview

This project develops a SKU-level demand forecasting model for one synthetic Zepto dark-store cluster in Mumbai. It uses historical daily sales, a festive calendar and SKU-level pricing to forecast demand and estimated sales value for the next four weeks.

The project covers:

- Synthetic data generation and data cleaning.
- SQL-based weekly demand aggregation.
- SKU-level baseline and festive demand calculations.
- Four-week demand and sales-value forecasting.
- Rolling-origin backtesting and model comparison.
- Forecast error and uncertainty estimation.
- Cold-start forecasting for newly launched SKUs.
- SQL-based SKU ranking and AI-generated SQL auditing.
- Reusable AI prompts and stakeholder decision documentation.

**Important:** The dataset is synthetic. It does not represent actual Zepto sales or live store operations.

## 2. Dataset and Forecast Scope

| Parameter | Details |
|---|---|
| Historical period | 2 January 2023 – 5 October 2025 |
| Historical weeks | 144 |
| Forecast origin | Week 144 |
| Forecast period | 6 October – 2 November 2025 |
| Forecast horizon | 4 weeks (weeks 145–148) |
| Total SKUs | 33 |
| Established SKUs | 30 |
| Cold-start SKUs | 3 |
| Store cluster | One synthetic Mumbai dark-store cluster |
| Currency | Indian Rupees (INR) |
| Random seed | 2608 |

## 3. Repository Structure

```text
capstone-zepto-sampurna/
│
├── ai/
│   ├── prompt_library.md
│   └── draft_audit.md
│
├── data/
│   ├── raw_daily_sales.csv
│   ├── sku_master.csv
│   ├── calendar.csv
│   ├── clean_daily_sales.csv
│   └── weekly_demand.csv
│
├── docs/
│   └── decision_memo.md
│
├── outputs/
│   ├── ai_draft_corrected_results.csv
│   ├── backtest.csv
│   ├── cold_start_intervals.csv
│   ├── cold_start_skus.csv
│   ├── forecast_cold_start.csv
│   ├── forecast_next4w.csv
│   ├── navratri_reality_check.csv
│   └── top3_skus_by_category.csv
│
├── sql/
│   ├── 01_weekly_demand.sql
│   ├── 02_corrected_ai_audit.sql
│   ├── 02_rank_forecast.sql
│   ├── 03_cold_start.sql
│   └── ai_draft.sql
│
├── generate_data.py
├── clean_data.py
├── forecast.py
├── backtest.py
├── cold_start.py
├── run_sql.py
├── requirements.txt
├── AI_LOG.md
└── README.md
```

## 4. Data Pipeline and Quality Results

### 4.1 Data Generation

The supplied `generate_data.py` script creates the synthetic daily sales data, SKU master and festive calendar using random seed 2608.

Generated files:

- `data/raw_daily_sales.csv`
- `data/sku_master.csv`
- `data/calendar.csv`

### 4.2 Data Cleaning

The `clean_data.py` script applies the required cleaning operations in order:

1. Removes exact duplicate rows.
2. Strips spaces from SKU IDs and converts them to uppercase.
3. Converts selling-price text into numeric INR values.
4. Sets `units_sold` values greater than 1,000 to blank.
5. Preserves missing sales quantities as missing values rather than replacing them with zero.

### A1 and A3 – Data Quality Results

| Cleaning check | Result |
|---|---:|
| Initial daily sales rows | 30,374 |
| Exact duplicate rows removed | 50 |
| Distinct raw SKU ID variations | 96 |
| Valid SKUs after normalization | 33 |
| Original missing sales quantities | 242 |
| Invalid quantities above 1,000 | 12 |
| Final missing sales quantities | 254 |
| Missing prices | 0 |
| Final cleaned rows | 30,324 |

The 254 missing quantities consist of 242 originally missing values and 12 invalid quantities blanked during cleaning.

Missing quantities are preserved because a blank represents an unavailable observation, not confirmed zero demand. Replacing missing values with zero would introduce unsupported sales information.

**Output:** `data/clean_daily_sales.csv`

### 4.3 Weekly Demand Aggregation

The SQL script `sql/01_weekly_demand.sql` joins cleaned daily sales with the calendar using the sale date and aggregates demand by SKU and week.

The official R1 definition is:

\[
\text{weekly\_units}=7\times\operatorname{AVG}(\text{non-blank daily units\_sold})
\]

The aggregation retains SKU, week, calendar and price information.

**Output:** `data/weekly_demand.csv`

### Weekly Dataset Validation

| Validation | Result |
|---|---:|
| Weekly records | 4,332 |
| Unique SKUs | 33 |
| Duplicate SKU-week combinations | 0 |
| Established SKUs | 30 |
| Weeks per established SKU | 144 |
| Cold-start SKUs | 3 |
| Weeks per cold-start SKU | 4 |

## 5. Forecasting Methodology

### 5.1 Main Forecast Model

The main model forecasts 30 established SKUs over four weeks. The three cold-start SKUs are handled separately.

**R2 – Baseline demand**

For a forecast week \(W\), the baseline is the mean weekly demand across non-festive weeks in the preceding 12-week window, \(W-12\) to \(W-1\).

A SKU qualifies only if it has at least four valid non-festive observations. A positive baseline is also required.

**R3 – Festive ratio**

\[
\text{Festive Ratio}=
\frac{\text{Festive Weekly Units}}{\text{SKU Baseline Units}}
\]

The ratio is calculated separately for each qualifying SKU and festive observation.

**R4 – Category-level festive multiplier**

The multiplier is the mean of qualifying SKU-level festive ratios for the same category and festival label. Only historical observations available up to the forecast origin are used.

No future observations are used to calculate the multipliers.

**R5 – Forecast calculation**

\[
\text{Forecast Units}=\text{Baseline Units}\times\text{Festive Multiplier}
\]

For non-festive weeks, the multiplier is 1.0.

\[
\text{Forecast Value}=\text{Forecast Units}\times\text{Price in INR}
\]

The main forecast contains 120 records: 30 established SKUs multiplied by four forecast weeks.

### 5.2 Rolling-Origin Backtesting – C2

The model is evaluated at three historical forecast origins:

- Week 94
- Week 113
- Week 134

At each origin, a four-week forecast is generated and compared with actual weekly demand. The festive-adjusted model is compared with a baseline-only forecast.

Mean Absolute Percentage Error (MAPE), reported as mean APE, is used for evaluation.

**Overall accuracy**

| Model | Mean APE |
|---|---:|
| Festive-adjusted model | 8.81% |
| Baseline-only model | 16.22% |

**Festive and non-festive accuracy**

| Week type | Festive-adjusted | Baseline-only |
|---|---:|---:|
| Festive | 10.39% | 28.17% |
| Non-festive | 7.69% | 7.69% |

**Accuracy by category**

| Category | Festive-adjusted | Baseline-only |
|---|---:|---:|
| Sweets | 7.92% | 22.10% |
| Dry Fruits | 10.10% | 18.59% |
| Diyas & Decor | 10.07% | 20.11% |
| Snacks | 8.70% | 16.27% |
| Beverages | 7.93% | 11.05% |
| Staples | 8.17% | 9.21% |

The festive-adjusted model improves overall accuracy, with the largest improvement during festive periods. Non-festive accuracy remains unchanged because the multiplier is 1.0 for non-festive weeks.

The backtest contains 360 records: three origins, 30 established SKUs and four forecast weeks per origin.

**Output:** `outputs/backtest.csv`

### 5.3 Forecast Error and Uncertainty – C3

Relative forecast error is calculated over the 360 backtest records:

\[
e=\frac{\text{Actual Units}-\text{Forecast Units}}{\text{Forecast Units}}
\]

The resulting statistics are:

| Statistic | Result |
|---|---:|
| Mean relative error (\(\mu\)) | 1.92% |
| Standard deviation (\(s\)) | 11.15% |
| Errors within \(\mu\pm1s\) | 66.94% |
| Errors within \(\mu\pm2s\) | 96.94% |
| Historical actuals inside forecast band | 96.67% |

The approximate empirical proportions are close to the 68% and 95% expectations.

The forecast band is calculated as:

\[
\text{Lower Bound}=
\text{Forecast}\times(1+\mu-1.96s)
\]

\[
\text{Upper Bound}=
\text{Forecast}\times(1+\mu+1.96s)
\]

Historical backtest coverage is 96.67%. This is an empirical estimate based on the available backtest records and does not guarantee future coverage.

The resulting `lower_units` and `upper_units` are included in `outputs/forecast_next4w.csv`.

### 5.4 Drift Monitoring

The project uses a monitoring threshold of 1.5 times the corresponding backtested MAPE. This is a chosen project monitoring rule, not a statistically guaranteed drift boundary.

| Monitoring metric | Backtested MAPE | Alert threshold |
|---|---:|---:|
| Overall | 8.81% | 13.22% |
| Festive | 10.39% | 15.59% |
| Sweets | 7.92% | 11.88% |
| Dry Fruits | 10.10% | 15.15% |
| Diyas & Decor | 10.07% | 15.10% |
| Snacks | 8.70% | 13.06% |
| Beverages | 7.93% | 11.89% |
| Staples | 8.17% | 12.25% |

These thresholds can flag possible deterioration when new actual sales data becomes available.

## 6. Main Forecast Results

The main forecast covers the 30 established SKUs for weeks 145–148.

### Four-week forecast summary

| Metric | Result |
|---|---:|
| Forecast records | 120 |
| Total forecast units | 87,707.23 |
| Total forecast value | ₹34,970,763.31 |

### Weekly forecast summary

| Week | Week start | Forecast units | Forecast value (INR) |
|---|---|---:|---:|
| 145 | 6 October 2025 | 17,603.73 | 6,908,890.52 |
| 146 | 13 October 2025 | 23,751.02 | 9,592,994.66 |
| 147 | 20 October 2025 | 29,851.68 | 12,222,899.36 |
| 148 | 27 October 2025 | 16,500.80 | 6,245,978.77 |

Week 147, labelled Diwali, has the highest forecast demand.

### Forecast uncertainty bounds

| Metric | Lower bound | Upper bound |
|---|---:|---:|
| Forecast units | 70,224.76 | 108,558.26 |
| Forecast value (INR) | ₹28,000,125.88 | ₹43,284,518.58 |

These bounds apply only to the 30 established SKUs. They are not uncertainty bounds for the three cold-start SKUs.

**Output:** `outputs/forecast_next4w.csv`

## 7. SQL Analysis – SKU Ranking

The SQL script `sql/02_rank_forecast.sql` ranks the top three SKUs in each category by total four-week forecast value. A window function calculates each SKU's share of its category's total forecast value.

### Top three SKUs by category

| Category | Rank | SKU ID | Four-week value (INR) | Category share |
|---|---:|---|---:|---:|
| Beverages | 1 | SKU025 | 1,009,204.85 | 30.52% |
| Beverages | 2 | SKU024 | 860,388.74 | 26.02% |
| Beverages | 3 | SKU022 | 760,680.77 | 23.00% |
| Diyas & Decor | 1 | SKU012 | 1,070,670.31 | 37.12% |
| Diyas & Decor | 2 | SKU011 | 878,182.87 | 30.45% |
| Diyas & Decor | 3 | SKU015 | 363,876.34 | 12.62% |
| Dry Fruits | 1 | SKU006 | 1,938,768.07 | 24.49% |
| Dry Fruits | 2 | SKU007 | 1,894,293.36 | 23.93% |
| Dry Fruits | 3 | SKU008 | 1,609,152.36 | 20.33% |
| Snacks | 1 | SKU016 | 1,119,986.19 | 36.65% |
| Snacks | 2 | SKU020 | 591,581.14 | 19.36% |
| Snacks | 3 | SKU018 | 475,725.03 | 15.57% |
| Staples | 1 | SKU029 | 3,449,487.31 | 28.42% |
| Staples | 2 | SKU026 | 2,982,037.91 | 24.57% |
| Staples | 3 | SKU030 | 2,794,611.32 | 23.03% |
| Sweets | 1 | SKU005 | 1,582,578.83 | 27.90% |
| Sweets | 2 | SKU004 | 1,273,620.09 | 22.46% |
| Sweets | 3 | SKU002 | 1,254,076.05 | 22.11% |

**Output:** `outputs/top3_skus_by_category.csv`

## 8. AI-Generated SQL Audit – D2

The supplied AI-generated SQL draft is retained in `sql/ai_draft.sql` and documented in `ai/draft_audit.md`.

The original query was executed against raw data and reviewed against the project's data-cleaning and forecasting rules. Eight defects were identified:

1. Use of raw data without the required cleaning.
2. Failure to normalize SKU identifiers.
3. Failure to handle invalid sales quantities.
4. Use of `SUM(units_sold)` instead of the required R1 weekly demand formula.
5. Category-level aggregation before SKU-level festive ratios.
6. Incorrect baseline construction and failure to exclude festive weeks.
7. Failure to enforce the minimum of four valid non-festive observations.
8. Incorrectly labelling week 95 as Diwali instead of Diwali run-up; week 96 is the actual Diwali week.

The corrected query in `sql/02_corrected_ai_audit.sql` uses cleaned weekly demand, calculates SKU-level baselines and ratios, enforces the observation requirement and evaluates weeks 95 and 96 separately.

### Corrected festive uplift results

| Week | Festival | Category | Qualifying SKUs | Corrected uplift |
|---|---|---|---:|---:|
| 95 | Diwali run-up | Beverages | 5 | 1.0962 |
| 95 | Diwali run-up | Diyas & Decor | 5 | 2.2799 |
| 95 | Diwali run-up | Dry Fruits | 5 | 1.6635 |
| 95 | Diwali run-up | Snacks | 5 | 1.4423 |
| 95 | Diwali run-up | Staples | 5 | 1.0731 |
| 95 | Diwali run-up | Sweets | 5 | 1.6311 |
| 96 | Diwali | Beverages | 5 | 1.1636 |
| 96 | Diwali | Diyas & Decor | 5 | 3.1683 |
| 96 | Diwali | Dry Fruits | 5 | 2.2919 |
| 96 | Diwali | Snacks | 5 | 1.8689 |
| 96 | Diwali | Staples | 5 | 1.2561 |
| 96 | Diwali | Sweets | 5 | 2.3962 |

The corrected results differ because the calculation now follows the required SKU-level baseline and festive-ratio logic instead of comparing category totals.

**Outputs:** `outputs/ai_draft_corrected_results.csv` and `ai/draft_audit.md`.

## 9. Cold-Start Forecasting – E3

The SQL script `sql/03_cold_start.sql` identifies SKUs with fewer than four valid non-festive observations in weeks 133–144.

The three identified SKUs are SKU031, SKU032 and SKU033. Each has only two valid non-festive observations and is excluded from the main forecast.

### Cold-start baselines

| SKU ID | Category | Baseline units | Price (INR) | Valid non-festive weeks |
|---|---|---:|---:|---:|
| SKU031 | Sweets | 613.0 | 625 | 2 |
| SKU032 | Sweets | 505.5 | 480 | 2 |
| SKU033 | Diyas & Decor | 304.5 | 185 | 2 |

Each SKU's own recent non-festive baseline is multiplied by the relevant category-level festive multiplier.

### Cold-start forecast summary

| Metric | Result |
|---|---:|
| Forecast records | 12 |
| Total forecast units | 8,747.68 |
| Total forecast value | ₹4,043,766.28 |

**Output:** `outputs/forecast_cold_start.csv`

### 9.1 Cold-Start Baseline Intervals

The baseline interval is calculated using:

\[
\text{Baseline}\pm1.96\times
\frac{\text{Sample Standard Deviation}}{\sqrt{n}}
\]

The sample standard deviation uses \(n-1\) degrees of freedom.

| SKU ID | n | Baseline units | Sample SD | Lower bound | Upper bound |
|---|---:|---:|---:|---:|---:|
| SKU031 | 2 | 613.0 | 59.40 | 530.68 | 695.32 |
| SKU032 | 2 | 505.5 | 84.15 | 388.88 | 622.12 |
| SKU033 | 2 | 304.5 | 43.13 | 244.72 | 364.28 |

These are baseline intervals, not full four-week festive forecast intervals.

### 9.2 Navratri Reality Check

The cold-start estimates are compared with actual Navratri demand in weeks 143 and 144.

| SKU ID | Week | Predicted units | Actual units | APE |
|---|---:|---:|---:|---:|
| SKU031 | 143 | 764.78 | 886 | 13.68% |
| SKU031 | 144 | 764.78 | 718 | 6.51% |
| SKU032 | 143 | 630.66 | 804 | 21.56% |
| SKU032 | 144 | 630.66 | 791 | 20.27% |
| SKU033 | 143 | 337.40 | 409 | 17.51% |
| SKU033 | 144 | 337.40 | 370 | 8.81% |

**Judgement:** This is a limited reality check, not independent validation. The category-level Navratri multipliers already include weeks 143 and 144 from the 30 established SKUs.

Each cold-start SKU has only two valid non-festive observations. For \(n=2\), the t multiplier is 12.71 rather than 1.96, making the corresponding intervals approximately 6.5 times wider. Therefore, the current baseline intervals are optimistic.

**Outputs:**
- `outputs/cold_start_skus.csv`
- `outputs/cold_start_intervals.csv`
- `outputs/navratri_reality_check.csv`

## 10. Combined Forecast Summary

The main and cold-start forecasts can be considered separately or combined to estimate total demand across all 33 SKUs.

| Metric | Combined result |
|---|---:|
| Total SKUs | 33 |
| Total forecast units | 96,454.91 |
| Total forecast value | ₹39,014,529.59 |

The main forecast and cold-start forecast remain separate outputs because the cold-start estimates have less historical support. The uncertainty bounds reported for the main forecast apply only to established SKUs and are not combined uncertainty bounds for all 33 SKUs.

## 11. Model Card – E2

**Model purpose:** Forecast weekly SKU-level demand and estimated sales value for the next four weeks for one synthetic Mumbai dark-store cluster.

**Data:** 144 historical weeks, from 2 January 2023 to 5 October 2025; 33 SKUs consisting of 30 established and 3 cold-start SKUs. Forecast period: 6 October to 2 November 2025.

**Method:**
1. Clean daily sales and preserve missing quantities.
2. Aggregate weekly demand using seven times average non-blank daily units.
3. Calculate non-festive baselines using the preceding 12 weeks.
4. Estimate category-level festive multipliers from historical SKU-level ratios.
5. Generate four-week forecasts and estimate uncertainty from backtesting errors.

**Performance:** Overall mean APE is 8.81%, compared with 16.22% for the baseline-only model. Historical forecast-band coverage is 96.67%. Relative errors fall within one and two standard deviations at 66.94% and 96.94%, respectively.

**Drift risks:** Monitor overall MAPE above 13.22%, festive MAPE above 15.59%, and category MAPE above the thresholds in Section 5.4.

**Limitations:** The dataset is synthetic and represents one simulated cluster. Only three historical forecast origins are used. Each festival has only two or three past occurrences. Cold-start SKUs have only two valid non-festive observations each. Promotions, stockouts, weather and competitor activity are not modelled.

## 12. Decision Memo – E1

The stakeholder decision memo is maintained separately in `docs/decision_memo.md`.

It summarises the four-week forecast for established SKUs, the peak Diwali week, the five highest-value SKUs, the separate cold-start estimate and the recommended replenishment review.

The five highest-value SKUs in the main forecast are SKU029, SKU026, SKU030, SKU006 and SKU007.

## 13. AI Usage and Reusable Prompts – D1, D3 and E4

- `ai/prompt_library.md` contains reusable prompts with names, use cases, inputs, tasks, context, constraints, required output formats, validation checks and update dates.
- `ai/draft_audit.md` documents the AI-generated SQL audit, identified defects, numerical evidence and corrected query.
- `AI_LOG.md` records the AI tool used, tasks, prompts, verification steps, changes and analysis limitations.

AI-generated suggestions were checked against the official project rules, code execution and generated outputs. They were not treated as automatically correct.

## 14. Run Order and Reproducibility

Run all commands from the repository root directory.

### Install dependencies

```bash
pip install -r requirements.txt
```

### Execute the pipeline

```bash
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python backtest.py
python cold_start.py
python run_sql.py sql/02_rank_forecast.sql outputs/top3_skus_by_category.csv
python run_sql.py sql/03_cold_start.sql outputs/cold_start_skus.csv
python run_sql.py sql/02_corrected_ai_audit.sql outputs/ai_draft_corrected_results.csv
```

The supplied `generate_data.py` and `run_sql.py` scripts are used without modification.

### Key execution results

| Check | Expected result |
|---|---:|
| Raw daily sales rows | 30,374 |
| Clean daily sales rows | 30,324 |
| Weekly demand rows | 4,332 |
| Main forecast rows | 120 |
| Backtest rows | 360 |
| Cold-start forecast rows | 12 |
| Top-three ranking rows | 18 |
| Corrected AI audit rows | 12 |

Key verified forecast and evaluation results:

```text
Main forecast:
87,707.23 units
INR 34,970,763.31

Cold-start forecast:
8,747.68 units
INR 4,043,766.28

Overall mean APE:
Festive-adjusted model: 8.81%
Baseline-only model: 16.22%

Historical forecast-band coverage:
96.67%
```

The values above are selected verified execution results, not a verbatim transcript of every console line. The generated CSV files contain the detailed outputs.

## 15. Conclusion

This project demonstrates an end-to-end SKU-level demand forecasting workflow using Python and SQL. It combines data cleaning, weekly demand aggregation, festive demand adjustment, rolling-origin backtesting, uncertainty estimation, SQL ranking, AI-assisted query auditing and cold-start forecasting.

The backtesting results indicate that festive demand adjustment improves forecasting accuracy compared with the baseline-only model, particularly during festive periods. The forecasts provide a structured starting point for replenishment planning while recognising the limitations of synthetic data, limited historical festival observations and sparse cold-start history.
