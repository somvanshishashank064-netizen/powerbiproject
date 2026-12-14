"""Clean raw Lending Club sample and engineer features per instruction.md (Phases 2-3)."""
from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/raw/loan_data.csv")
OUT_PATH = Path("data/processed/cleaned_loan_data.csv")

KEEP_COLS = [
    "id", "loan_amnt", "funded_amnt", "term_months", "int_rate", "installment",
    "grade", "sub_grade", "emp_length", "emp_length_sort", "home_ownership",
    "annual_inc", "income_category", "income_category_sort",
    "loan_amount_category", "loan_amount_category_sort",
    "issue_date", "issue_year", "issue_month",
    "loan_status", "loan_outcome", "is_charged_off",
    "purpose", "addr_state", "dti", "verification_status", "application_type",
    "total_pymnt", "total_rec_prncp", "total_rec_int", "recoveries",
]

INCOME_SORT = {"<=40K": 1, "40-70K": 2, "70-100K": 3, "100-150K": 4, ">150K": 5}
LOAN_AMNT_SORT = {"<=5K": 1, "5-10K": 2, "10-20K": 3, "20-30K": 4, ">30K": 5}
EMP_SORT = {
    "< 1 year": 1, "1 year": 2, "2 years": 3, "3 years": 4, "4 years": 5,
    "5 years": 6, "6 years": 7, "7 years": 8, "8 years": 9, "9 years": 10,
    "10+ years": 11, "Unknown": 12,
}


def main() -> None:
    df = pd.read_csv(RAW_PATH, low_memory=False)
    raw_count = len(df)

    # Phase 2 cleaning rules
    non_loan_rows = int(df["loan_amnt"].isna().sum())
    df = df.dropna(subset=["loan_amnt"]).copy()

    dup_rows = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    df["emp_length"] = df["emp_length"].fillna("Unknown")

    # Phase 3 feature engineering
    df["issue_date"] = pd.to_datetime(df["issue_d"], format="%b-%Y", errors="coerce")
    df["issue_year"] = df["issue_date"].dt.year.astype("Int64")
    df["issue_month"] = df["issue_date"].dt.month.astype("Int64")
    df["term_months"] = df["term"].astype(str).str.extract(r"(\d+)")[0].astype("Int64")

    df["income_category"] = pd.cut(
        df["annual_inc"],
        [0, 40000, 70000, 100000, 150000, float("inf")],
        include_lowest=True,
        labels=["<=40K", "40-70K", "70-100K", "100-150K", ">150K"],
    ).astype(object)
    df["income_category_sort"] = df["income_category"].map(INCOME_SORT).astype("Int64")

    df["loan_amount_category"] = pd.cut(
        df["loan_amnt"],
        [0, 5000, 10000, 20000, 30000, float("inf")],
        labels=["<=5K", "5-10K", "10-20K", "20-30K", ">30K"],
    ).astype(object)
    df["loan_amount_category_sort"] = df["loan_amount_category"].map(LOAN_AMNT_SORT).astype("Int64")

    df["emp_length_sort"] = df["emp_length"].map(EMP_SORT).astype("Int64")

    status = df["loan_status"].str.replace(
        "Does not meet the credit policy. Status:", "", regex=False
    ).str.strip()
    df["loan_outcome"] = status.replace({
        "Late (31-120 days)": "Late",
        "Late (16-30 days)": "Late",
        "In Grace Period": "Grace Period",
    })
    df["is_charged_off"] = (
        df["loan_outcome"].map({"Charged Off": 1, "Fully Paid": 0}).astype("Int64")
    )

    df["id"] = df["id"].astype("Int64")
    df["issue_date"] = df["issue_date"].dt.strftime("%Y-%m-%d")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned = df[KEEP_COLS].copy()
    cleaned.to_csv(OUT_PATH, index=False)

    co = int((cleaned["loan_outcome"] == "Charged Off").sum())
    fp = int((cleaned["loan_outcome"] == "Fully Paid").sum())
    cur = int((cleaned["loan_outcome"] == "Current").sum())
    late = int((cleaned["loan_outcome"] == "Late").sum())
    print(f"Raw rows: {raw_count:,} | Removed non-loan: {non_loan_rows} | Removed dup: {dup_rows}")
    print(f"Saved {len(cleaned):,} rows x {cleaned.shape[1]} cols -> {OUT_PATH}")
    print(f"Requested: {cleaned['loan_amnt'].sum():,.2f} | Funded: {cleaned['funded_amnt'].sum():,.2f}")
    print(f"Avg Loan: {cleaned['loan_amnt'].mean():,.2f} | Avg Rate: {cleaned['int_rate'].mean():.4f}%")
    print(f"Fully Paid: {fp:,} | Charged Off: {co:,} | Current: {cur:,} | Late: {late:,}")
    print(f"Charged Off Rate: {co / (co + fp) * 100:.4f}%")
    print("\nOutcome crosstab:")
    print(pd.crosstab(cleaned["loan_status"], cleaned["loan_outcome"]))


if __name__ == "__main__":
    main()
