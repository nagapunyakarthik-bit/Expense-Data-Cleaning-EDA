"""
Independent practical: college club expense cleaning and category analytics.

Run from this folder:
    python expense_cleaning.py
"""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent
INPUT = BASE / "expenses.csv"
CLEAN_OUTPUT = BASE / "clean.csv"
SUMMARY_OUTPUT = BASE / "outputs" / "category_totals.csv"
CHART_OUTPUT = BASE / "outputs" / "category_totals.png"
REPORT_OUTPUT = BASE / "outputs" / "execution_report.txt"

ALLOWED_CATEGORIES = {"Food", "Travel", "Education"}
REQUIRED_COLUMNS = [
    "transaction_id", "date", "category", "description", "amount", "payment_method"
]

def clean_expenses(data: pd.DataFrame):
    """Return cleaned rows and a dictionary describing each cleaning action."""
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
    if missing_columns:
        raise ValueError(f"Input is missing required columns: {missing_columns}")
    if data.empty:
        raise ValueError("Input table is empty; provide at least one expense row.")

    df = data[REQUIRED_COLUMNS].copy()
    original_rows = len(df)
    missing_amount_before = int(df["amount"].isna().sum() + df["amount"].astype("string").str.strip().eq("").sum())

    # Normalize string identifiers/categories before duplicate detection.
    for col in ["transaction_id", "category", "description", "payment_method"]:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace("", pd.NA)

    if df["transaction_id"].isna().any():
        raise ValueError("Every row must have a transaction_id; duplicate detection cannot proceed safely.")
    if df["category"].isna().any():
        raise ValueError("Every row must have a category.")

    df["category"] = df["category"].str.title()
    unknown = sorted(set(df["category"].dropna().astype(str)) - ALLOWED_CATEGORIES)
    if unknown:
        raise ValueError(
            f"Unexpected category value(s): {unknown}. Allowed categories are {sorted(ALLOWED_CATEGORIES)}."
        )

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    if df["date"].isna().any():
        raise ValueError("One or more dates are missing or invalid; correct them before analysis.")

    # Amounts arrive as text from CSV; parse explicitly. Commas are accepted as thousands separators.
    amount_text = df["amount"].astype("string").str.replace(",", "", regex=False).str.strip()
    amount_text = amount_text.replace("", pd.NA)
    parsed_amount = pd.to_numeric(amount_text, errors="coerce")
    invalid_text = amount_text.notna() & parsed_amount.isna()
    if invalid_text.any():
        bad_values = sorted(amount_text.loc[invalid_text].astype(str).unique().tolist())
        raise ValueError(f"Non-numeric amount value(s): {bad_values}. Correct the source data.")
    finite_values = parsed_amount.dropna().to_numpy(dtype=float)
    if finite_values.size and not np.isfinite(finite_values).all():
        raise ValueError("Amount values must be finite numbers; NaN and infinity are not valid expenses.")
    df["amount"] = parsed_amount
    if (df["amount"].dropna() < 0).any():
        raise ValueError("Negative expense amounts are invalid; correct the source data.")

    # Remove repeated imports by transaction ID, not by amount or full-row equality.
    duplicate_mask = df.duplicated(subset=["transaction_id"], keep="first")
    duplicate_ids = sorted(df.loc[duplicate_mask, "transaction_id"].astype(str).unique().tolist())
    df = df.loc[~duplicate_mask].copy()
    after_dedup_rows = len(df)

    # Preserve missingness with a boolean flag; impute category median only for analysis.
    df["amount_imputed"] = df["amount"].isna()
    all_missing_categories = sorted(
        df.loc[df["amount"].isna(), "category"].unique().tolist()
    )
    for category in all_missing_categories:
        valid_values = df.loc[(df["category"] == category) & df["amount"].notna(), "amount"]
        if valid_values.empty:
            raise ValueError(
                f"Cannot impute missing amount for category '{category}': no observed amounts in that category."
            )
        median_value = float(valid_values.median())
        df.loc[(df["category"] == category) & df["amount"].isna(), "amount"] = median_value

    df["description"] = df["description"].fillna("Unspecified")
    df["payment_method"] = df["payment_method"].fillna("Unknown").str.upper()
    df["amount"] = df["amount"].astype(float).round(2)
    df = df.sort_values(["date", "transaction_id"]).reset_index(drop=True)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    info = {
        "original_rows": original_rows,
        "rows_after_deduplication": after_dedup_rows,
        "clean_rows": len(df),
        "duplicate_rows_removed": original_rows - after_dedup_rows,
        "duplicate_transaction_ids": duplicate_ids,
        "missing_amounts_before": missing_amount_before,
        "imputed_amounts": int(df["amount_imputed"].sum()),
        "imputation_policy": "category median; imputed values flagged and not verified accounting values",
        "same_amount_distinct_ids_retained": True,
    }
    return df, info

def summarize(cleaned: pd.DataFrame) -> pd.DataFrame:
    if cleaned.empty:
        raise ValueError("No cleaned expense rows are available for category totals.")
    summary = (cleaned.groupby("category", as_index=False)
               .agg(total_amount=("amount", "sum"),
                    transaction_count=("transaction_id", "count"),
                    imputed_count=("amount_imputed", "sum"))
               .sort_values("total_amount", ascending=False)
               .reset_index(drop=True))
    summary["total_amount"] = summary["total_amount"].round(2)
    return summary

def make_chart(summary: pd.DataFrame, path=CHART_OUTPUT):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(summary["category"], summary["total_amount"])
    ax.set_title("College Club Expenses by Category")
    ax.set_xlabel("Expense category")
    ax.set_ylabel("Total expenses (INR ₹)")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    for index, value in enumerate(summary["total_amount"]):
        ax.annotate(f"₹{value:,.2f}", (index, value), xytext=(0, 4),
                    textcoords="offset points", ha="center")
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)

def run_analysis(input_path=INPUT):
    data = pd.read_csv(input_path, dtype={"transaction_id": "string", "amount": "string"})
    cleaned, info = clean_expenses(data)
    summary = summarize(cleaned)
    CLEAN_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(CLEAN_OUTPUT, index=False)
    summary.to_csv(SUMMARY_OUTPUT, index=False)
    make_chart(summary)
    lines = [
        "EXPENSE ANALYSIS EXECUTION REPORT",
        f"Input file: {input_path.name}",
        f"Original rows: {info['original_rows']}",
        f"Missing amounts before cleaning: {info['missing_amounts_before']}",
        f"Duplicate rows removed by transaction_id: {info['duplicate_rows_removed']}",
        f"Duplicate transaction IDs: {', '.join(info['duplicate_transaction_ids']) or 'None'}",
        f"Rows after deduplication: {info['rows_after_deduplication']}",
        f"Clean rows: {info['clean_rows']}",
        f"Imputed amounts: {info['imputed_amounts']}",
        f"Imputation policy: {info['imputation_policy']}",
        "",
        "CATEGORY TOTALS (INR):",
        summary.to_string(index=False),
        "",
        "Observation: distinct transaction IDs with equal amounts were retained as separate expenses.",
    ]
    REPORT_OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved: {CLEAN_OUTPUT}")
    print(f"Saved: {SUMMARY_OUTPUT}")
    print(f"Saved: {CHART_OUTPUT}")
    print(f"Saved: {REPORT_OUTPUT}")
    return cleaned, summary, info

if __name__ == "__main__":
    run_analysis()
