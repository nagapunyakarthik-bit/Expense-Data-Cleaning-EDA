# Independent Practical — College Club Expense Analytics

## Purpose
This independent task demonstrates a repeatable expense-cleaning workflow for a fictional college club. Each row represents one imported expense receipt. The transaction ID is the receipt/import key used to identify a repeated import. The dataset is fictional; it is not real accounting data.

## Data provenance and input
`expenses.csv` is a hand-authored fictional dataset created for this exercise. It contains 13 rows: 12 distinct transaction IDs and one repeated import of transaction `T005`. It includes one missing amount and two valid transactions (`T001` and `T003`) with the same amount but different IDs. Amounts are stored as CSV text and parsed explicitly as numeric values.

## Method and rationale
1. Read the original CSV while preserving amount text for explicit conversion.
2. Record the original row count and missing amount count.
3. Normalize transaction IDs and categories; validate dates and the allowed categories (`Food`, `Travel`, `Education`).
4. Convert amount strings to numeric values with `pandas.to_numeric`; reject non-empty malformed text, negative values and non-finite numbers (checked with NumPy).
5. Remove duplicate imports by `transaction_id`, keeping the first row. Equal amounts with different IDs are retained because amount equality alone does not establish a duplicate.
6. Impute a missing amount with the median of observed amounts in the same category. The imputed row is marked `amount_imputed=True`. This is an analytical estimate, not a verified accounting value; the untouched blank remains in `expenses.csv`.
7. Use `groupby` to calculate category totals and save a labeled Matplotlib bar chart.

## Environment and dependencies
- Python 3.9 or newer
- pandas
- NumPy
- Matplotlib

Install the dependencies from this folder:
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Correct execution order
From the `independent_task` directory:
```bash
python expense_cleaning.py
python -m unittest discover -s tests -v
```
The first command reads `expenses.csv` and generates `clean.csv`, `outputs/category_totals.csv`, `outputs/category_totals.png`, and `outputs/execution_report.txt`. The second command runs normal and boundary tests. Test and manual-verification evidence is stored in `outputs/test_report.csv` and `evidence/`.

## Actual run results
- Input rows: 13
- Duplicate imports removed by transaction ID: 1 (`T005`)
- Rows after deduplication / final clean rows: 12
- Missing amount values in raw input: 1
- Imputed amounts: 1 (category median for Travel: INR 150.00)
- Two same-amount transactions with different IDs were retained.
- Eight automated tests passed, including empty input, all-missing category amounts, unexpected category, duplicate-ID behavior, text-to-number conversion, malformed amount rejection and manual category-total calculation.
- The manual Food calculation is INR 1,100.00 and matches the Pandas groupby result.

## Outputs
- `clean.csv` — cleaned transactions with `amount_imputed` flag
- `outputs/category_totals.csv` — category totals, transaction counts and imputation counts
- `outputs/category_totals.png` — labeled category total chart; y-axis is INR
- `outputs/execution_report.txt` — actual run summary
- `outputs/test_report.csv` — test cases with expected and actual behavior
- `evidence/first_successful_run.txt` — output from the first successful run
- `evidence/automated_test_run.txt` — actual unittest output
- `evidence/manual_verification.txt` — manual arithmetic comparison

## Observations
The repeated `T005` import is removed while `T001` and `T003` remain because they are separate transaction IDs despite having equal amounts. The missing Travel amount is estimated as INR 150.00 using the median of the observed Travel amounts. Food is the largest category in this small sample.

## Limitations and failure behavior
- Median imputation is a statistical estimate, not proof of the actual receipt value; review the original receipt before using it for accounting.
- If a category has missing amounts but no observed amount from which to calculate a median, the script stops with a clear error instead of inventing a total.
- Empty input, unexpected categories, malformed non-numeric amount strings and non-finite values produce clear errors.
- The script removes repeated transaction IDs by keeping the first row; if a real system reuses IDs legitimately, the key policy must be changed.
- The dataset is small, fictional and limited to three categories; results cannot be generalized to real club spending.

## Controlled variation actually run
The baseline run retained 12 clean rows and removed only the repeated `T005` import. A separate in-memory variation changed the distinct transaction ID `T003` to `T001`. The changed run removed two repeated-ID rows in total (`T005` and the changed `T001`) and produced 11 clean rows. Thus, one additional row was removed by changing only the ID. The baseline's `T001` and `T003` records have equal amounts but different IDs, so both remain in the baseline result. Full before/after evidence is in `evidence/controlled_variation.txt`; the original `expenses.csv` was not modified.
