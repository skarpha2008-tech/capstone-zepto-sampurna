# Zepto SKU-Level Demand Forecasting

## Project Overview

This project forecasts SKU-level demand for a synthetic Zepto dark-store cluster in Mumbai. It uses historical daily sales data, festive calendar information, and SKU-level pricing to generate four-week demand forecasts.

The project focuses on:
- Data generation and cleaning
- Weekly demand aggregation using SQL
- SKU-level demand forecasting
- Festive demand adjustment
- Rolling-origin backtesting
- Forecast uncertainty estimation
- Cold-start forecasting for newly launched SKUs
- SQL-based category ranking

## Dataset Information

- Historical period: 2 January 2023 – 5 October 2025
- Forecast period: 6 October – 2 November 2025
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
- Handling invalid sales quantities
- Identification of missing values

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

The aggregation uses `SUM(units_sold)` to calculate weekly demand.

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

The main forecasting model predicts demand for the 30 established SKUs over the next four weeks.

The model incorporates:
- Historical weekly demand
- Baseline demand patterns
- Festive demand adjustments
- SKU-level selling prices

The forecast generates 120 records (30 SKUs × 4 weeks).

### 2. Rolling-Origin Backtesting

The model is evaluated using three historical forecast origins:

- Week 94
- Week 113
- Week 134

A baseline-only model is compared with the festive-adjusted model.

**Overall Forecast Accuracy:**

| Model | MAPE (%) |
|---|---:|
| Festive-adjusted model | 9.20 |
| Baseline-only model | 16.53 |

**Festive vs Non-Festive Accuracy:**

| Week Type | Festive-Adjusted MAPE (%) | Baseline-Only MAPE (%) |
|---|---:|---:|
| Festive | 11.03 | 28.63 |
| Non-festive | 7.89 | 7.89 |

**MAPE by Category:**

| Category | Festive-Adjusted MAPE (%) | Baseline-Only MAPE (%) |
|---|---:|---:|
| Beverages | 8.84 | 11.86 |
| Diyas & Decor | 10.95 | 20.49 |
| Dry Fruits | 9.98 | 18.35 |
| Snacks | 8.60 | 16.50 |
| Staples | 8.55 | 9.69 |
| Sweets | 8.28 | 22.29 |

The festive-adjusted model achieves lower overall MAPE, with particularly strong improvements in Sweets and Diyas & Decor.

### 3. Forecast Error and Uncertainty

The backtesting process estimates forecast error statistics:

| Metric | Value |
|---|---:|
| Mean error (μ) | 0.0228 |
| Standard deviation (s) | 0.117 |
| Within 1 standard deviation | 68.89% |
| Within 2 standard deviations | 95.00% |
| Historical forecast interval coverage | 95.00% |

The historical forecast interval contains 342 out of 360 actual observations.

### 4. Drift Monitoring

The drift monitoring thresholds are based on 1.5 times the corresponding backtested MAPE.

| Monitoring Metric | Threshold |
|---|---:|
| Overall MAPE | 13.80% |
| Festive MAPE | 16.55% |
| Category-level MAPE | 1.5 × category MAPE |

These thresholds can be used to identify deterioration in forecast accuracy.

## Main Forecast Results

**Four-Week Forecast Summary:**

| Metric | Forecast |
|---|---:|
| Forecast records | 120 |
| Total forecast units | 86,963.30 |
| Total forecast value | ₹34,611,710.74 |

**Forecast Uncertainty Bounds:**

| Metric | Lower Bound | Upper Bound |
|---|---:|---:|
| Forecast units | 68,996.15 | 108,895.97 |
| Forecast value (INR) | ₹27,460,722.00 | ₹43,340,996.38 |

These uncertainty bounds apply to the 30 established SKUs.

Output: `outputs/forecast_next4w.csv`

## SQL Analysis

SQL queries are used to identify the top three SKUs by forecast value within each product category.

**Top Three SKUs by Category:**

| Category | Rank | SKU ID | Four-Week Value (INR) | Category Share (%) |
|---|---:|---|---:|---:|
| Beverages | 1 | SKU025 | 1,005,493.11 | 30.52 |
| Beverages | 2 | SKU024 | 857,224.33 | 26.02 |
| Beverages | 3 | SKU022 | 757,883.08 | 23.00 |
| Diyas & Decor | 1 | SKU012 | 1,071,156.58 | 37.21 |
| Diyas & Decor | 2 | SKU011 | 878,581.71 | 30.52 |
| Diyas & Decor | 3 | SKU015 | 364,041.60 | 12.65 |
| Dry Fruits | 1 | SKU006 | 1,912,967.55 | 24.46 |
| Dry Fruits | 2 | SKU007 | 1,832,392.45 | 23.43 |
| Dry Fruits | 3 | SKU008 | 1,614,125.48 | 20.64 |
| Snacks | 1 | SKU016 | 1,098,227.94 | 36.22 |
| Snacks | 2 | SKU020 | 590,948.85 | 19.49 |
| Snacks | 3 | SKU018 | 475,216.56 | 15.67 |
| Staples | 1 | SKU029 | 3,275,830.91 | 27.39 |
| Staples | 2 | SKU026 | 2,989,899.97 | 25.00 |
| Staples | 3 | SKU030 | 2,801,979.23 | 23.42 |
| Sweets | 1 | SKU005 | 1,576,146.09 | 28.03 |
| Sweets | 2 | SKU004 | 1,268,443.18 | 22.56 |
| Sweets | 3 | SKU002 | 1,248,978.58 | 22.21 |

Output: `outputs/top3_skus_by_category.csv`

## Cold-Start Forecasting

Three newly launched SKUs (SKU031, SKU032, and SKU033) are forecast separately because they have limited historical observations.

Each cold-start SKU has only two valid non-festive weekly observations available for baseline estimation.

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
| Total forecast units | 8,722.39 |
| Total forecast value | ₹4,029,227.75 |

Output: `outputs/forecast_cold_start.csv`

The cold-start forecasts do not have independently calculated uncertainty bounds.

## Combined Forecast Summary

Combining the main forecast and cold-start forecast gives:

| Metric | Combined Forecast |
|---|---:|
| Total SKUs | 33 |
| Total forecast units | 95,685.69 |
| Total forecast value | ₹38,640,938.49 |

The uncertainty bounds reported above apply only to established SKUs and should not be interpreted as combined uncertainty bounds.

## How to Run the Project

Run the following commands from the project root directory:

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

1. The festive-adjusted model achieves an overall MAPE of 9.20%, compared with 16.53% for the baseline-only model.
2. Festive demand adjustment substantially improves forecasting accuracy during festive weeks.
3. Sweets and Diyas & Decor show particularly large improvements over the baseline model.
4. The historical forecast interval achieves 95.00% coverage in backtesting.
5. SQL analysis identifies the highest-value SKUs within each product category.
6. Cold-start forecasting provides demand estimates for newly launched products with limited historical data.

## Limitations

- The dataset is synthetic and represents one simulated Mumbai dark-store cluster.
- Backtesting uses three historical forecast origins.
- Only a limited number of festive periods are available for evaluation.
- Cold-start forecasts rely on only two valid non-festive observations per new SKU.
- The model does not include promotions, stockouts, weather, competitor activity, or real-time inventory information.
- Cold-start forecasts do not have independently estimated uncertainty bounds.

## Conclusion

This project demonstrates an end-to-end SKU-level demand forecasting workflow combining Python, SQL, festive demand analysis, rolling-origin backtesting, uncertainty estimation, and cold-start forecasting.

The results show that incorporating festive demand patterns can improve forecasting accuracy and provide useful demand estimates for inventory and replenishment planning.
