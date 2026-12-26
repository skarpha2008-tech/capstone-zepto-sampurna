# Zepto SKU-Level Demand Forecasting

## Project Overview

This project forecasts SKU-level demand for a synthetic Zepto dark-store cluster in Mumbai. It uses historical daily sales data, festive calendar information, and SKU-level pricing to generate four-week demand forecasts.

The project focuses on:

- Synthetic data generation and data cleaning
- Weekly demand aggregation using SQL
- SKU-level demand forecasting
- Festive demand adjustment
- Rolling-origin backtesting
- Forecast uncertainty estimation
- Cold-start forecasting for newly launched SKUs
- SQL-based category and SKU ranking

## Dataset Information

- Historical period: 2 January 2023 – 5 October 2025
- Forecast period: 6 October – 2 November 2025
- Forecast origin: Week 144
- Forecast horizon: 4 weeks
- Total SKUs: 33
- Established SKUs: 30
- Cold-start SKUs: 3
- Store cluster: One synthetic Mumbai dark-store cluster

## Project Structure

```text
capstone-zepto-sampurna/
│
├── ai/
├── data/
├── docs/
├── outputs/
├── sql/
│
├── generate_data.py
├── clean_data.py
├── forecast.py
├── backtest.py
├── cold_start.py
├── run_sql.py
├── README.md
└── AI_LOG.md
```

## Data Pipeline

### 1. Data Generation

The `generate_data.py` script generates synthetic daily sales data, SKU master data, and a calendar containing festive information.

Generated files:

- `data/raw_daily_sales.csv`
- `data/sku_master.csv`
- `data/calendar.csv`

### 2. Data Cleaning

The `clean_data.py` script performs:

- Removal of exact duplicate records
- SKU ID normalization
- Selling price cleaning
- Handling of invalid sales quantities
- Identification and handling of missing values

**Data quality results:**

| Metric | Result |
|---|---:|
| Initial daily sales rows | 30,374 |
| Duplicate rows removed | 50 |
| Distinct raw SKU ID variants | 96 |
| Valid SKUs after normalization | 33 |
| Original missing units | 242 |
| Units above 1,000 set to missing | 12 |
| Final missing units | 254 |
| Missing prices | 0 |
| Final cleaned rows | 30,324 |

Output: `data/clean_daily_sales.csv`

### 3. Weekly Demand Aggregation

SQL is used to aggregate cleaned daily sales into weekly SKU-level demand.

The aggregation uses `SUM(units_sold)` to calculate weekly demand rather than multiplying an average by seven. This avoids overstating demand when some daily observations are missing.

Output:

- `data/weekly_demand.csv`

**Weekly dataset validation:**

| Metric | Result |
|---|---:|
| Total weekly records | 4,332 |
| Unique SKUs | 33 |
| Duplicate SKU-week combinations | 0 |
| Established SKUs | 30 |
| Weeks per established SKU | 144 |
| Cold-start SKUs | 3 |
| Weeks per cold-start SKU | 4 |

## Forecasting Methodology

### 1. Main Forecast Model

The main forecasting model predicts demand for 30 established SKUs over the next four weeks.

The model uses a baseline-plus-festive-adjustment approach.

**Baseline demand:**

For each SKU, normal demand is calculated using the average weekly sales from the previous 12 weeks, considering only non-festive weeks.

At least four valid non-festive observations are required to calculate the baseline.

**Festive demand adjustment:**

The model calculates historical demand ratios for festive weeks by comparing actual festive demand with the corresponding baseline demand.

These ratios are averaged by product category and festival to obtain category-level festive multipliers.

The final forecast is calculated as:

`Forecast Units = Baseline Units × Festive Multiplier`

For non-festive weeks, the multiplier is 1.0. When a category-festival multiplier is available, it is applied to the baseline.

**Forecast value:**

`Forecast Value = Forecast Units × SKU Price`

The model uses historical data available up to the forecast origin to calculate the baseline and festive multipliers.

The main forecast generates 120 records (30 SKUs × 4 weeks).

### 2. Rolling-Origin Backtesting

The model is evaluated using three historical forecast origins:

- Week 94
- Week 113
- Week 134

At each origin, the model generates a four-week forecast and compares it with actual demand.

A festive-adjusted model is compared with a baseline-only model.

Mean Absolute Percentage Error (MAPE) is used to evaluate forecasting accuracy.

**Overall Forecast Accuracy:**

| Model | MAPE (%) |
|---|---:|
| Festive-adjusted model | 8.81 |
| Baseline-only model | 16.22 |

**Festive vs Non-Festive Accuracy:**

| Week Type | Festive-Adjusted MAPE (%) | Baseline-Only MAPE (%) |
|---|---:|---:|
| Festive | 10.39 | 28.17 |
| Non-festive | 7.69 | 7.69 |

**MAPE by Category:**

| Category | Festive-Adjusted MAPE (%) | Baseline-Only MAPE (%) |
|---|---:|---:|
| Sweets | 7.92 | 22.10 |
| Dry Fruits | 10.10 | 18.59 |
| Diyas & Decor | 10.07 | 20.11 |
| Snacks | 8.70 | 16.27 |
| Beverages | 7.93 | 11.05 |
| Staples | 8.17 | 9.21 |

The festive-adjusted model achieves lower overall MAPE than the baseline-only model. The improvement is particularly noticeable in festive demand patterns and categories such as Sweets and Diyas & Decor.

Output: `outputs/backtest.csv`

### 3. Forecast Error and Uncertainty Estimation

Forecast uncertainty is estimated using relative forecast errors from historical backtesting.

The model calculates the mean and standard deviation of relative errors. These statistics are used to construct lower and upper forecast bounds using a 1.96 standard-deviation interval.

The bounds are calculated as:

`Lower Bound = Forecast Units × (1 + μ - 1.96 × s)`

`Upper Bound = Forecast Units × (1 + μ + 1.96 × s)`

Where:

- `μ` = Mean relative forecast error
- `s` = Standard deviation of relative forecast error

These bounds provide an estimate of forecast uncertainty based on historical model errors.

### 4. Drift Monitoring

Drift monitoring thresholds are based on 1.5 times the corresponding backtested MAPE.

| Monitoring Metric | Threshold |
|---|---:|
| Overall MAPE | 13.21% |
| Festive MAPE | 15.59% |
| Category-level MAPE | 1.5 × category MAPE |

These thresholds can be used to identify possible deterioration in forecast accuracy when new actual sales data becomes available.

## Main Forecast Results

The main model generates a four-week forecast for 30 established SKUs.

**Four-Week Forecast Summary:**

| Metric | Forecast |
|---|---:|
| Forecast records | 120 |
| Total forecast units | 87,707.23 |
| Total forecast value | ₹34,970,763.31 |

**Weekly Forecast Summary:**

| Week | Week Start | Forecast Units | Forecast Value (INR) |
|---|---|---:|---:|
| 145 | 6 October 2025 | 17,603.73 | 6,908,890.52 |
| 146 | 13 October 2025 | 23,751.02 | 9,592,994.66 |
| 147 | 20 October 2025 | 29,851.68 | 12,222,899.36 |
| 148 | 27 October 2025 | 16,500.80 | 6,245,978.77 |

**Forecast Uncertainty Bounds:**

| Metric | Lower Bound | Upper Bound |
|---|---:|---:|
| Forecast units | 70,224.76 | 108,558.26 |
| Forecast value (INR) | ₹28,000,125.88 | ₹43,284,518.58 |

These uncertainty bounds apply only to the 30 established SKUs.

Output: `outputs/forecast_next4w.csv`

## SQL Analysis

SQL queries are used to identify the top three SKUs by forecast value within each product category.

The ranking is based on the total four-week forecast value.

**Top Three SKUs by Category:**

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

## Cold-Start Forecasting

Three newly launched SKUs (SKU031, SKU032, and SKU033) are forecast separately because they have limited historical observations.

Each cold-start SKU has only two valid non-festive weekly observations available for baseline estimation.

The cold-start model uses the average of the available non-festive observations as its baseline. It then applies the corresponding category-level festive multiplier when available.

**Cold-Start Results:**

| SKU ID | Baseline Units | Price (INR) |
|---|---:|---:|
| SKU031 | 613.0 | 625 |
| SKU032 | 505.5 | 480 |
| SKU033 | 304.5 | 185 |

**Cold-Start Forecast Summary:**

| Metric | Result |
|---|---:|
| Forecast records | 12 |
| Total forecast units | 8,747.68 |
| Total forecast value | ₹4,043,766.28 |

Output: `outputs/forecast_cold_start.csv`

The repository also contains `outputs/cold_start_intervals.csv`, which provides baseline uncertainty estimates for the cold-start SKUs. These are baseline intervals, not independently calculated four-week festive forecast intervals.

## Combined Forecast Summary

Combining the main forecast and cold-start forecast gives:

| Metric | Combined Forecast |
|---|---:|
| Total SKUs | 33 |
| Total forecast units | 96,454.91 |
| Total forecast value | ₹39,014,529.59 |

The uncertainty bounds reported in the main forecast section apply only to established SKUs. They should not be interpreted as combined uncertainty bounds for all 33 SKUs.

## How to Run the Project

Run the following commands from the project root directory.

Install the required Python libraries first:

```bash
pip install pandas numpy
```

Run the project scripts in the following order:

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

## Key Findings

1. The festive-adjusted model achieves an overall MAPE of 8.81%, compared with 16.22% for the baseline-only model.
2. Festive demand adjustment improves forecasting accuracy during festive weeks.
3. Sweets and Diyas & Decor show particularly noticeable improvements over the baseline model.
4. The model generates four-week demand and revenue forecasts for 30 established SKUs.
5. Cold-start forecasting provides demand estimates for three newly launched SKUs with limited historical observations.
6. SQL analysis identifies the highest-value SKUs within each product category.
7. The combined forecast estimates 96,454.91 units and ₹39,014,529.59 in forecast value across all 33 SKUs.

## Limitations

- The dataset is synthetic and represents one simulated Mumbai dark-store cluster.
- Backtesting uses three historical forecast origins.
- Only a limited number of festive periods are available for evaluation.
- Cold-start forecasts rely on only two valid non-festive observations per new SKU.
- The model does not include promotions, stockouts, weather, competitor activity, or real-time inventory information.
- Cold-start forecasts do not have independently estimated four-week forecast uncertainty bounds.
- Forecast uncertainty estimates are based on historical backtesting and may not capture every future demand pattern.

## Conclusion

This project demonstrates an end-to-end SKU-level demand forecasting workflow combining Python, SQL, festive demand analysis, rolling-origin backtesting, uncertainty estimation, and cold-start forecasting.

The results show that incorporating festive demand patterns can improve forecasting accuracy and provide useful demand estimates for inventory planning and replenishment decisions.
