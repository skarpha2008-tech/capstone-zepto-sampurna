# AI Prompt Library

## 1. Category-Level Festive Demand Multiplier

### Name
Category-Level Festive Demand Multiplier

### Use When
Calculating historical festive demand ratios and category-level festive multipliers.

### Inputs
- Weekly demand table: {weekly_demand}
- SKU master table: {sku_master}
- Forecast origin: {origin}
- Baseline window: {previous_12_weeks}

### Task
Calculate SKU-level normal-demand baselines, festive demand ratios, and category-level festive multipliers.

### Context
This project forecasts four weeks of SKU-level demand for one synthetic Mumbai dark-store cluster.

### Constraints
1. Use only the supplied tables and columns.
2. Calculate each SKU's baseline using the previous 12 weeks.
3. Exclude festive weeks from the baseline.
4. Require at least four valid non-festive observations.
5. Calculate festive ratio as festive weekly demand divided by its baseline.
6. Calculate the multiplier as the mean ratio for the same category and festival label.
7. Use only data available up to the forecast origin.
8. Do not use future observations.
9. Do not replace missing demand with zero.
10. State every assumption.

### Available Columns
weekly_demand:
- sku_id: string
- week_no: integer
- week_start: date
- is_festive_week: integer
- festival_label: string or blank
- weekly_units: numeric
- price_inr: numeric

sku_master:
- sku_id: string
- category: string

### Required Format
1. Explain the calculation.
2. Provide SQL or Python code.
3. List assumptions.
4. Show the expected output columns.
5. Explain how the result can be verified.

### Check Before Sending
- [ ] Baseline uses the previous 12 weeks.
- [ ] Festive weeks are excluded from the baseline.
- [ ] Four valid observations are required.
- [ ] Ratios are calculated at SKU level.
- [ ] Multipliers are grouped by category and festival.
- [ ] No future information is used.
- [ ] Missing values are not treated as zero.

### Last Updated
26 December 2026


## 2. SQL Data Quality and Logic Audit

### Name
SQL Data Quality and Logic Audit

### Use When
Reviewing AI-generated SQL for demand forecasting.

### Inputs
- Raw table: {raw_table}
- Cleaned table: {cleaned_table}
- Calendar table: {calendar_table}
- SKU master table: {sku_master}
- Target week: {target_week}
- Business rules: {business_rules}

### Task
Audit the supplied SQL query against the project requirements and dataset structure.

### Context
The project requires SKU-level weekly demand, non-festive baselines, festive ratios, and category-level multipliers.

### Constraints
Check:
1. Whether raw or cleaned data is used correctly.
2. Whether duplicate rows are removed.
3. Whether SKU identifiers are normalized.
4. Whether missing and invalid values are handled correctly.
5. Whether festive weeks are excluded from baselines.
6. Whether aggregation is performed at SKU level.
7. Whether the baseline window is rolling.
8. Whether at least four valid observations are required.
9. Whether the correct festival labels are used.
10. Whether future information is excluded.

Use only the supplied schema. Do not invent data or results.

### Required Format
For every defect, provide:
- Defect name
- Incorrect SQL or query pattern
- Evidence and numerical proof
- Why it matters
- Correction

Also provide a before-and-after comparison by category.

### Check Before Sending
- [ ] Raw duplicates checked.
- [ ] SKU identifiers normalized.
- [ ] Invalid values handled.
- [ ] Missing values preserved.
- [ ] Festive weeks excluded from baseline.
- [ ] SKU-level ratios calculated first.
- [ ] Rolling 12-week window used.
- [ ] Minimum of four observations enforced.
- [ ] Festival labels checked.
- [ ] Corrected query executed.

### Last Updated
26 December 2026
