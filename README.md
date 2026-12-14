# Banking Customer & Loan Analytics

An end-to-end descriptive analytics project on Lending Club accepted loans (`2007–2018`) combining **Python** (sampling, data quality assessment, cleaning, feature engineering), **MySQL 8** (relational schema, NULL-safe import, business & validation queries), and a 4-page **Power BI** interactive dashboard.

> **Sample Caveat:** All metrics in this repository describe a reproducible random sample of **30,000 real loans** drawn from `accepted_2007_to_2018Q4.csv.gz` (`python/00_make_sample.py`), not the entire ~2.26M-row Lending Club dataset. This is a **descriptive** historical analysis and does not predict future defaults.

---

## Dashboard Preview

### 1. Executive Overview
![Executive Overview](screenshots/powerbi_1_executive.png)

### 2. Borrower Profile
![Borrower Profile](screenshots/powerbi_2_borrower.png)

### 3. Repayment & Performance
![Repayment & Performance](screenshots/powerbi_3_performance.png)

### 4. Risk & Charge-Off Analysis
![Risk & Charge-Off Analysis](screenshots/powerbi_4_risk.png)

---

## Key Sample Metrics (30,000 Real Loans)

| Metric | Value | Notes |
|---|---:|---|
| Loan Records | `30,000` | `17,783` resolved (`14,186` Fully Paid, `3,597` Charged Off), `12,217` unresolved |
| Total Requested Amount | `$451,592,875` | Mean `$15,053.10` per loan |
| Total Funded Amount | `$451,422,400` | Mean interest rate `13.11%` |
| Charged-Off Rate (Resolved) | `20.23%` | `3,597 / (3,597 + 14,186)` — excludes Current, Late, Grace Period, Default |
| Principal / Interest Received | `$283.19M` / `$73.33M` | Plus `$4.55M` post-charge-off recoveries |

---

## Project Structure

```text
Banking-Customer-Loan-Analytics/
├── data/
│   ├── raw/loan_data.csv                     # 30,000 sampled raw rows (gitignored)
│   └── processed/cleaned_loan_data.csv       # 30,000 cleaned rows x 31 columns (gitignored)
├── python/
│   ├── 00_make_sample.py                     # Reproducible 30,000-row sampler
│   ├── build_cleaned_data.py                 # Cleaning & feature engineering pipeline
│   └── build_powerbi_project.py              # TMDL + PBIR Power BI project generator
├── sql/
│   ├── 01_create_tables.sql                  # MySQL 8 database, table DDL & NULL-safe CSV import
│   └── 02_business_analysis.sql              # Q1–Q15, A1–A10 & validation queries
├── powerbi/
│   ├── banking_loan_dashboard.pbix           # Self-contained Power BI Desktop dashboard
│   ├── banking_loan_dashboard.pbip           # Power BI Project source (TMDL + PBIR)
│   ├── banking_loan_dashboard.SemanticModel/ # Semantic model, Date table & 12 DAX measures
│   └── banking_loan_dashboard.Report/        # 4-page PBIR visual & theme definitions
├── documentation/
│   ├── data_dictionary.md                    # Verified inventory of all 151 raw & 31 processed columns
│   ├── cleaning_log.md                       # Cleaning rules, crosstab, excluded columns & validation
│   └── business_insights.md                  # Findings, numbers, caveats & recommendations
├── screenshots/                              # Power BI dashboard page captures
├── instruction.md
└── README.md
```

---

## How to Reproduce

1. **Sample raw data** (requires `accepted_2007_to_2018Q4.csv.gz` from Kaggle):
   ```bash
   python python/00_make_sample.py path/to/accepted_2007_to_2018Q4.csv.gz
   ```
2. **Clean and engineer features**:
   ```bash
   python python/build_cleaned_data.py
   ```
3. **Run MySQL schema, import & business queries**:
   ```bash
   mysql --local-infile=1 -u <user> -p < sql/01_create_tables.sql
   mysql -u <user> -p loan_analytics < sql/02_business_analysis.sql
   ```
4. **Open Power BI dashboard**:
   - Open `powerbi/banking_loan_dashboard.pbix` in Power BI Desktop (Windows), or regenerate the `.pbip` source via `python python/build_powerbi_project.py`.

---

## Documentation
- [Data Dictionary](documentation/data_dictionary.md) — Verified schemas for all 151 raw columns and 31 processed columns.
- [Cleaning Log](documentation/cleaning_log.md) — Cleaning rules, outlier checks, `loan_status` × `loan_outcome` crosstab, excluded column list, and cross-tool validation.
- [Business Insights & Recommendations](documentation/business_insights.md) — Data-backed findings, exact loan counts, limitations, and monitoring recommendations.
