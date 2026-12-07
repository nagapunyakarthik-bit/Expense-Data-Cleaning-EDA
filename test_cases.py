"""Automated normal and boundary tests. Run: python -m unittest discover -s tests -v"""
import sys
import unittest
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from expense_analysis import clean_expenses, category_summary

class ExpenseCleaningTests(unittest.TestCase):
    def test_normal_case_removes_exact_duplicate_and_missing_amount(self):
        sample = pd.DataFrame([
            ["2026-02-01","food","Groceries",100,"upi",""],
            ["2026-02-01","food","Groceries",100,"upi",""],
            ["2026-02-02","travel","Bus",None,"cash","missing amount"],
        ], columns=["date","category","description","amount","payment_method","notes"])
        result = clean_expenses(sample)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["category"], "Food")
        self.assertEqual(float(result.iloc[0]["amount"]), 100.0)

    def test_boundary_empty_dataset(self):
        sample = pd.DataFrame(columns=["date","category","description","amount","payment_method","notes"])
        result = clean_expenses(sample)
        self.assertTrue(result.empty)
        self.assertTrue(category_summary(result).empty)

    def test_boundary_negative_amount_is_removed(self):
        sample = pd.DataFrame([
            ["2026-02-01","Food","Snack",-20,"Cash","invalid negative"],
            ["2026-02-02","Food","Snack",20,"Cash","valid"],
        ], columns=["date","category","description","amount","payment_method","notes"])
        result = clean_expenses(sample)
        self.assertEqual(len(result), 1)
        self.assertEqual(float(result.iloc[0]["amount"]), 20.0)

    def test_boundary_missing_required_column_raises_error(self):
        sample = pd.DataFrame({"date":["2026-02-01"], "amount":[10]})
        with self.assertRaises(ValueError):
            clean_expenses(sample)

    def test_category_summary_totals(self):
        sample = pd.DataFrame([
            ["2026-02-01","Food","Snack",20,"Cash",""],
            ["2026-02-02","Food","Meal",30,"UPI",""],
            ["2026-02-03","Travel","Bus",10,"Cash",""],
        ], columns=["date","category","description","amount","payment_method","notes"])
        result = clean_expenses(sample)
        summary = category_summary(result).set_index("category")
        self.assertEqual(summary.loc["Food", "total_expense"], 50)
        self.assertEqual(summary.loc["Travel", "transaction_count"], 1)

if __name__ == "__main__":
    unittest.main()
