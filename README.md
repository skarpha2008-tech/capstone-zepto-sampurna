
# Zepto SKU-Level Demand Forecasting

## Model Card

### 1. Model Purpose
This model forecasts SKU-level demand for the next four weeks for one synthetic Mumbai dark-store cluster. It helps the category team plan replenishment around festive demand.

### 2. Forecast Period and Data
- Historical period: 2 January 2023 – 5 October 2025.
- Forecast period: 6 October – 2 November 2025.
- Forecast origin: Week 144.
- Main forecast: 30 established SKUs.
- Cold-start SKUs: SKU031, SKU032 and SKU033, forecast separately.

### 3. Forecasting Method
1. Calculate each SKU's baseline as the mean of its previous 12 non-festive weeks, requiring at least 4 valid observations.
2. Calculate historical festive ratios by dividing festive demand by the corresponding baseline.
3. Calculate category-level festival multipliers by averaging qualifying SKU ratios for each festival label.
4. Forecast each future week by multiplying the baseline by the relevant category-festival multiplier; use 1 for non-festive weeks.
5. Calculate forecast value by multiplying forecast units by the SKU's selling price in INR.

### 4. Backtest Accuracy
Three historical forecast origins were tested, producing 360 backtest rows.

- Overall MAPE: 8.81% for the festive-adjusted model versus 16.22% for the baseline-only model.
- Festive MAPE: 10.39% versus 28.17%.
- Non-festive MAPE: 7.69% for both models.
- Mean relative error: 0.0192; standard deviation: 0.1115.
- Historical interval coverage: 96.67%.

### 5. Drift Monitoring and Refit Triggers
- Overall rolling four-week MAPE above 13.22% (1.5 times the backtest MAPE).
- Festive-only MAPE above 15.59% (1.5 times the backtest festive MAPE).
- Any category's rolling MAPE above 1.5 times its own backtest category MAPE.

If a threshold is crossed, investigate data quality and demand changes, then review and refit the model.

### 6. Limitations
- The dataset is synthetic and does not represent actual Zepto sales.
- Only three historical forecast origins were backtested.
- Each festival has only a small number of historical occurrences, limiting multiplier reliability.
- Cold-start SKUs have only two non-festive observations, so their forecasts and uncertainty intervals are less reliable.
- The model does not account for promotions, stockouts, weather or competitor activity.

## A3. Data Quality Log

| Check | Finding | Action taken |
|---|---:|---|
| Raw sales rows | 30,374 | Preserved original file |
| Exact duplicate rows | 50 | Removed duplicates |
| Distinct raw SKU IDs | 96 | Normalized SKU IDs |
| Valid SKU IDs | 33 | Retained valid SKUs |
| Originally missing units | 242 | Kept as missing |
| Units above 1,000 | 12 | Set to missing |
| Missing units after cleaning | 254 | Not converted to zero |
| Missing prices after cleaning | 0 | Cleaned prices into INR |

The cleaned dataset contains 30,324 rows and 33 distinct SKUs. The weekly demand dataset contains 4,332 rows across 144 weeks.

## C2. Backtesting Results

Three historical forecast origins (weeks 94, 113 and 134) were tested, producing 360 backtest observations.

| Model | Overall MAPE |
|---|---:|
| Festive-adjusted model | 8.81% |
| Baseline-only model | 16.22% |

The festive-adjusted model achieved lower overall MAPE. Its largest improvements were in Sweets and Diyas & Decor. Non-festive MAPE was 7.69% for both models. Festive MAPE was 10.39% for the adjusted model and 28.17% for the baseline-only model.


## B2. Main Forecast Summary

| Forecast week | Forecast units | Forecast value (INR) |
|---|---:|---:|
| 145 | 17,603.73 | 6,908,890.52 |
| 146 | 23,751.02 | 9,592,994.66 |
| 147 (Diwali) | 29,851.68 | 12,222,899.36 |
| 148 | 16,500.80 | 6,245,978.77 |
| **Total** | **87,707.23** | **34,970,763.31** |

### Top Five SKUs by Four-Week Forecast Value

| SKU | Forecast value (INR) |
|---|---:|
| SKU029 | 3,449,487.31 |
| SKU026 | 2,982,037.91 |
| SKU030 | 2,794,611.32 |
| SKU006 | 1,938,768.07 |
| SKU007 | 1,894,293.36 |

## C3. Forecast Uncertainty

The relative forecast error had a mean of 0.0192 and standard deviation of 0.1115. Historical forecast interval coverage was 96.67% (348 out of 360 observations).

- Units: 70,224.76–108,558.26
- Forecast value: ₹2,80,00,125.88–₹4,32,84,518.58

These are historical-error-based estimates, not guarantees.

## E3. Cold-Start Forecast

SKU031, SKU032 and SKU033 have only two valid non-festive observations each in the recent baseline period. They were forecast separately using their available demand averages and category-festival multipliers.

The separate cold-start forecast contains 12 rows and has a combined forecast value of ₹40,43,766.28.

These forecasts have greater uncertainty because of limited history. Their baseline uncertainty estimates use only two observations. The historical reality check is not independent validation because the multipliers were estimated using historical data that includes the checked weeks.

## How to Run the Project

Run these commands from the project root folder, in this order:

1. Generate synthetic source data once: `python generate_data.py`
2. Clean daily sales data: `python clean_data.py`
3. Create weekly demand: `python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv`
4. Generate the main forecast: `python forecast.py`
5. Run backtesting: `python backtest.py`
6. Generate the cold-start forecast: `python cold_start.py`
7. Rank top three SKUs per category: `python run_sql.py sql/02_rank_forecast.sql outputs/top3_skus_by_category.csv`
8. Identify cold-start SKUs: `python run_sql.py sql/03_cold_start.sql outputs/cold_start_skus.csv`

Do not rerun `generate_data.py` unless you intentionally want to regenerate the synthetic source data.

## Sample Execution Results

```text
RAW DAILY SALES: 30374 rows
CLEANED DAILY SALES: 30324 rows
VALID SKU IDs: 33
MISSING UNITS AFTER CLEANING: 254
WEEKLY DEMAND: 4332 rows
FORECAST ORIGIN: Week 144
FORECAST WEEKS: 145–148
FESTIVE-ADJUSTED MODEL MAPE: 8.81%
BASELINE-ONLY MODEL MAPE: 16.22%
MAIN FORECAST UNITS: 87707.23
MAIN FORECAST VALUE (INR): 34970763.31
LOWER FORECAST UNITS: 70224.76
UPPER FORECAST UNITS: 108558.26
LOWER FORECAST VALUE (INR): 28000125.88
UPPER FORECAST VALUE (INR): 43284518.58
```

## Important Limitations

This project uses synthetic data and does not represent actual Zepto sales. The model has only three historical backtest origins and limited historical examples for some festivals. It does not account for promotions, stockouts, weather or competitor activity. Results should be validated against real operational data before business use.
