
# AI Prompt Library

## Task: Build a Category-Level Festive Demand Multiplier

### Context
I am building a SKU-level demand forecasting model for a Zepto dark-store cluster. The goal is to forecast demand for the next four weeks while accounting for festive demand patterns.

### Constraints
1. Use only the provided synthetic dataset.
2. Calculate the baseline using the previous 12 weeks.
3. Exclude festive weeks from the baseline.
4. Require at least 4 valid non-festive weeks.
5. Calculate the festive ratio as festive weekly demand divided by the baseline.
6. Calculate the multiplier as the mean festive ratio for the same category and festival label.
7. Use only historical data up to the forecast origin.
8. Do not use future information.
9. Handle missing values carefully.
10. Do not assume missing demand is zero.

### Required Output
- Explain the calculation step by step.
- Provide Python code using pandas and NumPy.
- Use the columns available in the supplied dataset.
- Include clear function names and comments.
- Identify assumptions and limitations.
- Do not invent data or results.

### Verification
Check that:
- Baselines exclude festive weeks.
- Each baseline has at least 4 valid observations.
- Festival multipliers are calculated by category and festival label.
- No data after the forecast origin is used.


## Reusable Prompt: Audit and Correct SQL Queries

### Name
SQL Data Quality and Logic Audit

### Use When
Reviewing AI-generated SQL queries that calculate demand, baselines, festive ratios, or category-level results.

### Inputs
- Dataset tables: {table_names}
- Target week: {target_week}
- Required baseline window: {baseline_start} to {baseline_end}
- Required output columns: {output_columns}
- Business rules: {business_rules}

### Prompt
Act as a SQL reviewer for a SKU-level demand forecasting project.

Review the supplied SQL query against the business rules and dataset structure.

Check for:
1. Use of raw data instead of cleaned data.
2. Duplicate records and inconsistent SKU identifiers.
3. Missing or invalid demand values.
4. Inclusion of festive weeks in the normal-demand baseline.
5. Category-level aggregation before SKU-level calculations.
6. Incorrect or fixed baseline windows instead of rolling 12-week windows.
7. Minimum requirement of four valid non-festive observations.
8. Incorrect festival labels or joins.

For every defect:
- Explain why it is a problem.
- Identify evidence from the dataset or query.
- Provide a corrected SQL approach.

Do not invent table names, columns, or results.
Use only the supplied schema and business rules.
List assumptions explicitly.

### Check Before Sending
- [ ] Raw data quality issues have been checked.
- [ ] Duplicate records are handled.
- [ ] SKU identifiers are normalized.
- [ ] Missing and invalid demand values are handled.
- [ ] Festive weeks are excluded from baselines.
- [ ] SKU-level calculations are performed first.
- [ ] The baseline uses the correct rolling 12-week window.
- [ ] At least four valid observations are required.
- [ ] Festival labels match the calendar exactly.
- [ ] The corrected query has been executed and verified.

### Last Updated
26 December 2026
