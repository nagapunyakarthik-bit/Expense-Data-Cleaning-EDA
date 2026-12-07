# Implementation plan

1. **Input:** `expenses.csv`, a fictional college-club expense export with transaction ID, date, category, description, amount and payment method.
2. **Expected outputs:** `clean.csv`, category totals in `outputs/category_totals.csv`, a labeled chart in `outputs/category_totals.png`, execution evidence and a test report.
3. **Order:** inspect row/missing-value counts; normalize identifiers and categories; convert amount text to numeric; reject invalid IDs/dates/categories/negative amounts; remove duplicate transaction IDs while keeping the first import; impute a missing amount using the median of valid amounts in the same category; flag imputed values; calculate totals; save outputs; run tests.
4. **Dependencies:** Python 3.9+, pandas, NumPy and Matplotlib. The implementation uses Pandas for CSV/groupby and numeric conversion, NumPy (`isfinite`) to reject infinite numeric values, and Matplotlib for the chart.
5. **Missing-value policy:** use the median of observed amounts within the same category. Mark the imputed row with `amount_imputed=True`. This is an analytical estimate, not a verified accounting amount; the original blank is preserved in `expenses.csv`.
6. **Duplicate policy:** transaction ID is the unique receipt/import key. Keep the first row for a repeated ID and report the repeated IDs. Equal amounts with different IDs are retained as separate valid transactions.
