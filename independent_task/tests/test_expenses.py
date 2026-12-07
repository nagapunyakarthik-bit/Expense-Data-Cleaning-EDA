"""Independent practical tests. Run: python -m unittest discover -s tests -v"""
import sys
import unittest
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from expense_cleaning import clean_expenses, summarize

COLS = ["transaction_id","date","category","description","amount","payment_method"]

class ExpenseTests(unittest.TestCase):
    def test_normal_deduplicates_by_id_and_keeps_equal_amount_different_ids(self):
        data = pd.DataFrame([
            ["A1","2026-01-01","Food","Meal","100","UPI"],
            ["A2","2026-01-02","Food","Snack","100","Cash"],
            ["A1","2026-01-01","Food","Meal","100","UPI"],
        ], columns=COLS)
        clean, info = clean_expenses(data)
        self.assertEqual(len(clean), 2)
        self.assertEqual(info["duplicate_rows_removed"], 1)
        self.assertEqual(clean["transaction_id"].nunique(), 2)
        self.assertEqual(clean["amount"].sum(), 200)

    def test_missing_amount_is_category_median_and_flagged(self):
        data = pd.DataFrame([
            ["A1","2026-01-01","Travel","Bus","100","Cash"],
            ["A2","2026-01-02","Travel","Auto","", "UPI"],
            ["A3","2026-01-03","Travel","Train","200","UPI"],
        ], columns=COLS)
        clean, _ = clean_expenses(data)
        row = clean.loc[clean["transaction_id"] == "A2"].iloc[0]
        self.assertEqual(row["amount"], 150)
        self.assertTrue(bool(row["amount_imputed"]))

    def test_empty_table_returns_useful_error(self):
        with self.assertRaisesRegex(ValueError, "Input table is empty"):
            clean_expenses(pd.DataFrame(columns=COLS))

    def test_all_missing_amounts_in_category_returns_useful_error(self):
        data = pd.DataFrame([
            ["A1","2026-01-01","Food","Meal","","UPI"],
        ], columns=COLS)
        with self.assertRaisesRegex(ValueError, "no observed amounts"):
            clean_expenses(data)

    def test_unexpected_category_returns_useful_error(self):
        data = pd.DataFrame([
            ["A1","2026-01-01","Housing","Rent","100","UPI"],
        ], columns=COLS)
        with self.assertRaisesRegex(ValueError, "Unexpected category"):
            clean_expenses(data)

    def test_text_amount_with_thousands_separator_is_converted(self):
        data = pd.DataFrame([
            ["A1","2026-01-01","Food","Supplies","1,250.50","UPI"],
        ], columns=COLS)
        clean, _ = clean_expenses(data)
        self.assertEqual(float(clean.iloc[0]["amount"]), 1250.50)

    def test_non_numeric_amount_text_returns_useful_error(self):
        data = pd.DataFrame([
            ["A1","2026-01-01","Food","Supplies","not-recorded","UPI"],
        ], columns=COLS)
        with self.assertRaisesRegex(ValueError, "Non-numeric amount"):
            clean_expenses(data)

    def test_manual_category_total(self):
        data = pd.DataFrame([
            ["A1","2026-01-01","Food","Meal","100","UPI"],
            ["A2","2026-01-02","Food","Snack","200","Cash"],
            ["A3","2026-01-03","Travel","Bus","50","Cash"],
        ], columns=COLS)
        clean, _ = clean_expenses(data)
        summary = summarize(clean).set_index("category")
        self.assertAlmostEqual(float(summary.loc["Food","total_amount"]), 300.0, places=2)

if __name__ == "__main__":
    unittest.main()
