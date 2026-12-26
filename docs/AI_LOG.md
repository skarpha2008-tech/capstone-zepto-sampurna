
# AI Usage Log

## AI Tool Used
- Tool: ChatGPT (OpenAI)
- Purpose: Understanding the project requirements, planning the workflow, drafting code, explaining concepts, and debugging errors.

## Tasks Where AI Assisted

### 1. Data Cleaning
- **Asked:** How to inspect and clean the raw sales data.
- **AI assistance:** Drafted the Python cleaning script and explained the cleaning rules.
- **Checked:** Row counts, duplicate records, distinct SKU IDs, missing values, and invalid demand values.
- **Changes and decisions:** Kept the raw data unchanged, removed exact duplicates, normalized SKU IDs, cleaned prices, and treated invalid demand values as missing rather than zero.

### 2. SQL and Weekly Demand
- **Asked:** How to aggregate daily sales into weekly SKU-level demand.
- **AI assistance:** Drafted the SQL query and explained the joins and aggregation.
- **Checked:** Total rows, SKU count, week count, and the number of records for newly launched SKUs.

### 3. Forecasting and Backtesting
- **Asked:** How to build a festive-adjusted SKU-level forecasting model and evaluate it.
- **AI assistance:** Helped draft the forecasting and backtesting scripts and explained the baseline, festive multipliers, MAPE, and forecast intervals.
- **Checked:** Forecast rows, forecast weeks, festive labels, model accuracy, and comparison with the baseline-only model.

### 4. SQL Ranking and Cold-Start Forecasting
- **Asked:** How to rank SKUs by forecast value and forecast newly launched SKUs with limited history.
- **AI assistance:** Drafted the ranking query, cold-start query, and cold-start forecasting logic.
- **Checked:** Category rankings, number of available observations, forecast outputs, and uncertainty calculations.
- **Limitation recorded:** Cold-start SKUs have only two non-festive observations, so their estimates are less reliable.

### 5. AI Draft Audit
- **Asked:** How to review an AI-generated SQL draft for data-quality and logic problems.
- **AI assistance:** Helped identify weaknesses and prepare a corrected query.
- **Checked:** The original query's aggregation level, baseline period, festive-week inclusion, and use of raw data.
- **Correction:** Updated the query to use cleaned weekly demand, SKU-level baselines, and non-festive observations. Corrected the festival label to match the dataset.

### 6. Documentation
- **Asked:** How to prepare the prompt library, decision memo, model card, and project documentation.
- **AI assistance:** Helped structure and draft these documents.
- **Checked:** Forecast totals, model accuracy figures, project dates, limitations, and required submission sections.

## Supplied Project Scripts
The provided `generate_data.py` and `run_sql.py` scripts were supplied with the project brief and were used without modification.

## Verification Approach
AI-generated code and suggestions were checked by running the scripts in Google Colab and inspecting the resulting tables, row counts, CSV files, and calculations. Outputs were compared with the project requirements wherever possible.

## Analysis Limitations
- The dataset is synthetic and cannot establish actual Zepto sales patterns.
- Only three historical forecast origins were used for backtesting.
- Historical festival observations are limited.
- Cold-start forecasts rely on very little non-festive history.
- The model does not include promotions, stockouts, weather, or competitor activity.
- Forecast results have not been validated against live business operations.
