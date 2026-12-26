# AI Usage Log

## 1. AI Tool Used

- **Tool:** ChatGPT (OpenAI)
- **Purpose:** Understanding project requirements, planning the workflow, drafting and reviewing code, debugging, interpreting results, and preparing documentation.

## 2. Record of AI-Assisted Tasks

### Task 1: Understanding Project Requirements

- **Tool:** ChatGPT
- **Asked:** Explain the official capstone brief, required deliverables, forecasting rules, and evaluation criteria.
- **Checked:** Compared the suggested workflow with the official project requirements.
- **Change:** Followed the specified project structure, forecast horizon, data rules, and submission requirements.

### Task 2: Data Cleaning

- **Tool:** ChatGPT
- **Asked:** Help develop a Python script to clean daily sales data.
- **Checked:** Compared raw and cleaned row counts, duplicate records, SKU counts, missing values, and invalid quantities.
- **Change:** Removed exact duplicates, normalized SKU IDs, converted prices, and preserved missing sales quantities instead of replacing them with zero.

### Task 3: Weekly Demand Aggregation

- **Tool:** ChatGPT
- **Asked:** Help write SQL to aggregate daily sales into weekly SKU-level demand.
- **Checked:** Verified the number of weekly records, unique SKUs, and SKU-week combinations.
- **Change:** Applied the official R1 formula: weekly demand equals seven multiplied by the average of non-blank daily sales quantities.

### Task 4: Forecasting and Backtesting

- **Tool:** ChatGPT
- **Asked:** Explain and help implement SKU-level baselines, festive multipliers, four-week forecasts, and rolling-origin backtesting.
- **Checked:** Verified forecast rows, forecast periods, festive adjustments, actual-versus-predicted values, and mean absolute percentage errors.
- **Change:** Used the previous 12 weeks for non-festive baselines, category-level festive multipliers, and the three specified backtesting origins.

### Task 5: SQL Ranking and Cold-Start Forecasting

- **Tool:** ChatGPT
- **Asked:** Help implement category-level SKU ranking and a separate forecasting approach for newly launched SKUs.
- **Checked:** Verified category rankings, observation counts, forecast records, and calculated values.
- **Change:** Kept the three cold-start SKUs separate from the main forecast because each has only two valid non-festive observations.

### Task 6: AI-Generated SQL Draft Audit

- **Tool:** ChatGPT
- **Asked:** Help review an AI-generated SQL draft and identify defects in its data handling and calculation logic.
- **Checked:** Reviewed the query structure, data sources, aggregation level, festive-week filtering, and baseline period.
- **Change:** Documented the identified defects, their evidence, and the required corrections in `ai/draft_audit.md`.

### Task 7: Prompt Library

- **Tool:** ChatGPT
- **Asked:** Help create reusable prompts for weekly demand, forecasting, and SQL analysis.
- **Checked:** Compared the prompts with the official forecasting definitions, required column names, constraints, and expected output formats.
- **Change:** Organized reusable prompts with inputs, instructions, validation checks, and update information in `ai/prompt_library.md`.

### Task 8: Documentation and Decision Support

- **Tool:** ChatGPT
- **Asked:** Help prepare the README, model card, AI usage log, and stakeholder decision memo.
- **Checked:** Compared reported figures with forecast CSVs, backtesting results, cold-start outputs, and project requirements.
- **Change:** Documented the forecasting methodology, results, uncertainty estimates, limitations, and inventory-planning recommendations.

## 3. Supplied Project Scripts

The supplied `generate_data.py` and `run_sql.py` scripts were used without modification, as required by the project brief.

## 4. Verification Approach

AI-generated suggestions and code were checked using Google Colab and the project's generated CSV files.

Verification included:

- Comparing raw and cleaned data row counts.
- Checking missing values, duplicates, and SKU counts.
- Verifying weekly demand aggregation.
- Checking forecast periods and forecast record counts.
- Comparing model forecasts with actual demand during backtesting.
- Checking category rankings and cold-start results.
- Comparing documented totals and metrics with generated outputs.

AI suggestions were not treated as automatically correct. Project-specific definitions and calculated results were checked against the official capstone requirements and available data.

## 5. Analysis Limitations

- The dataset is synthetic and does not represent verified live Zepto sales.
- The model represents only one simulated Mumbai dark-store cluster.
- Backtesting uses three historical forecast origins.
- Each festival has only two or three historical occurrences, limiting the reliability of festive multipliers.
- Cold-start SKUs have only two valid non-festive observations each.
- The model does not include promotions, stockouts, weather, or competitor activity.
- Forecast uncertainty estimates are based on historical backtesting and may not capture all future demand patterns.
- The model has not been validated using live business operations.
