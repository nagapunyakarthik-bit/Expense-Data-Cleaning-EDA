"""
Expense Data Cleaning & Exploratory Analysis
Run: python expense_analysis.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
INPUT_FILE = ROOT / "expenses.csv"
OUTPUT_FILE = ROOT / "clean.csv"
CHART_FILE = ROOT / "outputs" / "category_expenses.png"

REQUIRED_COLUMNS = ["date", "category", "description", "amount", "payment_method", "notes"]

def clean_expenses(data: pd.DataFrame) -> pd.DataFrame:
    """Validate, normalize, de-duplicate and impute expense records."""
    missing_columns = set(REQUIRED_COLUMNS) - set(data.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    cleaned = data[REQUIRED_COLUMNS].copy()
    # Normalize text fields; blank strings are treated as missing.
    for col in ["category", "description", "payment_method", "notes"]:
        cleaned[col] = cleaned[col].astype("string").str.strip()
        cleaned[col] = cleaned[col].replace("", pd.NA)

    cleaned["date"] = pd.to_datetime(cleaned["date"], errors="coerce")
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")
    cleaned.loc[cleaned["amount"] < 0, "amount"] = np.nan

    # Rows without a usable date, category or amount cannot be reliably analysed.
    cleaned = cleaned.dropna(subset=["date", "category", "amount"])
    # Remove exact duplicate records after standardizing values.
    cleaned = cleaned.drop_duplicates().copy()

    # Fill optional descriptive fields with explicit placeholders.
    cleaned["description"] = cleaned["description"].fillna("Unspecified")
    cleaned["payment_method"] = cleaned["payment_method"].fillna("Unknown")
    cleaned["notes"] = cleaned["notes"].fillna("")

    cleaned["category"] = cleaned["category"].str.title()
    cleaned["description"] = cleaned["description"].str.strip()
    cleaned["payment_method"] = cleaned["payment_method"].str.upper()
    cleaned["amount"] = cleaned["amount"].round(2)
    cleaned = cleaned.sort_values(["date", "category"]).reset_index(drop=True)
    cleaned["date"] = cleaned["date"].dt.strftime("%Y-%m-%d")
    return cleaned

def category_summary(cleaned: pd.DataFrame) -> pd.DataFrame:
    """Return total and count for each category, highest spend first."""
    if cleaned.empty:
        return pd.DataFrame(columns=["category", "total_expense", "transaction_count"])
    summary = (cleaned.groupby("category", as_index=False)
               .agg(total_expense=("amount", "sum"),
                    transaction_count=("amount", "size"))
               .sort_values("total_expense", ascending=False))
    summary["total_expense"] = summary["total_expense"].round(2)
    return summary.reset_index(drop=True)

def create_chart(summary: pd.DataFrame, output_path: Path = CHART_FILE) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(9, 5))
    if summary.empty:
        plt.text(0.5, 0.5, "No expense data available", ha="center", va="center")
        plt.axis("off")
    else:
        plt.bar(summary["category"], summary["total_expense"])
        plt.xlabel("Expense Category")
        plt.ylabel("Total Expense (INR ₹)")
        plt.title("Category-wise Expense Summary")
        plt.xticks(rotation=25, ha="right")
        plt.grid(axis="y", linestyle="--", alpha=0.35)
        for i, value in enumerate(summary["total_expense"]):
            plt.text(i, value, f"₹{value:,.0f}", ha="center", va="bottom", fontsize=8)
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()

def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input dataset not found: {INPUT_FILE}")
    original = pd.read_csv(INPUT_FILE)
    cleaned = clean_expenses(original)
    cleaned.to_csv(OUTPUT_FILE, index=False)
    summary = category_summary(cleaned)
    create_chart(summary)
    print(f"Original records: {len(original)}")
    print(f"Clean records: {len(cleaned)}")
    print(f"Removed records: {len(original) - len(cleaned)}")
    print("\nCategory-wise expense totals (INR):")
    print(summary.to_string(index=False))
    print(f"\nSaved cleaned data: {OUTPUT_FILE}")
    print(f"Saved chart: {CHART_FILE}")

if __name__ == "__main__":
    main()
