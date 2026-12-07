# Expense Data Cleaning & Exploratory Analysis

## Project overview
This project uses a fictional personal-expense dataset to demonstrate data preprocessing and exploratory data analysis with Python, NumPy, Pandas and Matplotlib. All values are fictional and denominated in Indian Rupees (INR).

## Project files
```text
Expense-Data-Cleaning-EDA/
├── expenses.csv                 # Original data (24 rows; includes missing amounts and exact duplicates)
├── clean.csv                    # Generated cleaned data
├── expense_analysis.py          # Cleaning, summary and chart generation
├── requirements.txt
├── README.md
├── outputs/
│   └── category_expenses.png    # Category-wise bar chart
└── tests/
    └── test_cases.py            # Normal and boundary tests
```

## Requirements
- Python 3.9+
- pandas
- numpy
- matplotlib

## Setup and execution
1. Download or clone this repository.
2. Open a terminal in the project directory.
3. (Recommended) Create and activate a virtual environment.
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the analysis:
   ```bash
   python expense_analysis.py
   ```
The script reads `expenses.csv`, writes `clean.csv`, creates `outputs/category_expenses.png`, and prints category totals in the terminal.

## Cleaning approach
- Selects and validates the required columns.
- Trims whitespace and treats blank text as missing.
- Converts dates and amounts to appropriate data types.
- Treats invalid dates, missing categories, missing amounts and negative amounts as unusable records and removes them.
- Removes exact duplicate records.
- Fills optional description and payment method fields with `Unspecified` and `Unknown`; blank notes are retained as empty text.
- Standardizes category capitalization and payment-method capitalization.
- Sorts the final dataset by date and category.

## Analysis
The script calculates total expense and transaction count for each category, sorts categories by total spend, and creates a labelled bar chart. The chart is saved as `outputs/category_expenses.png`.

## Testing
Run:
```bash
python -m unittest discover -s tests -v
```
Test coverage includes:
1. Normal case: duplicate record and missing amount handling.
2. Boundary case: empty dataset.
3. Boundary case: negative amount rejection.
4. Boundary case: missing required column raises a clear error.
5. Normal case: category totals and transaction counts.

## Observations
- The original dataset intentionally contains missing amount values and repeated rows to make cleaning demonstrable.
- Category totals are calculated only from valid, non-duplicate transactions.
- The category summary makes it easier to compare spending patterns and identify the largest expense category.

## Limitations
- The dataset is small, fictional and does not represent actual spending.
- Missing amounts are excluded rather than estimated, because an unknown expense value cannot be safely inferred from this sample.
- Only exact duplicate rows are removed. Similar-looking transactions on different dates or with different descriptions are retained.
- No currency conversion, tax treatment, budgeting or time-series forecasting is performed.

## Data privacy
No personal, confidential, account or credential information is included.
