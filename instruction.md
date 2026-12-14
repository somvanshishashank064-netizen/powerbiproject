# Banking Customer & Loan Analytics: Project Instructions

> **Status: DRAFT v0.1.** The dataset has not been inspected yet. Every column name below is **expected** from public Lending Club files, **not verified**. Section 5 and all code will be checked against your actual CSV in Phase 1.

## 1. Project overview
An end-to-end analysis of real Lending Club loans: Python (cleaning, EDA), MySQL (business queries), Power BI (dashboard), GitHub (publishing).

## 2. Business problem
A lender needs to know where its money is going, how loans have performed, and which segments have lost more often.

## 3. Business objectives
1. Describe the portfolio: volume, amounts, pricing, purpose.
2. Profile borrowers: income, employment, home ownership.
3. Measure repayment outcomes and principal and interest received.
4. Compare historical charge-off rates across segments.
5. Give recommendations with stated limitations.

This is **descriptive** analysis. It does not predict future defaults.

## 4. Dataset source
https://www.kaggle.com/datasets/wordsforthewise/lending-club

Use the **accepted** loans file, `accepted_2007_to_2018Q4.csv.gz` (public sources report about 2.26 million rows and 151 columns). The rejected-applications file is not needed.

The raw file is about 1.6 GB unpacked, so this project can start from a random sample of real rows (see section 8). Totals from a sample describe the sample, not all of Lending Club. Say so in the README and dashboard.

## 5. Column descriptions (PENDING VERIFICATION)
| Expected column | Meaning |
|---|---|
| id | Loan identifier |
| loan_amnt | Amount requested |
| funded_amnt | Amount funded |
| term | Repayment period |
| int_rate | Interest rate (%) |
| installment | Monthly payment |
| grade, sub_grade | Lending Club risk grade |
| emp_length | Years employed |
| home_ownership | Rent, own, mortgage, etc. |
| annual_inc | Self-reported annual income |
| verification_status | Whether income was verified |
| issue_d | Month the loan was issued |
| loan_status | Status at the data snapshot |
| purpose | Borrower's stated reason |
| dti | Debt-to-income ratio (%) |
| addr_state | US state |
| application_type | Individual or joint |
| total_pymnt | Total payments received |
| total_rec_prncp | Principal received |
| total_rec_int | Interest received |
| recoveries | Amount recovered after charge-off |

## 6. Software and libraries
Python 3.10+, pandas, numpy, matplotlib, seaborn, jupyter, MySQL 8, MySQL Workbench, Power BI Desktop (Windows), Git.

## 7. Folder structure
```
Banking-Customer-Loan-Analytics/
├── data/raw/loan_data.csv            (you create this; never edited)
├── data/processed/cleaned_loan_data.csv
├── python/00_make_sample.py
├── python/01_data_understanding.ipynb   (Phase 1)
├── python/02_data_cleaning.ipynb        (Phase 2-3)
├── python/03_eda_analysis.ipynb         (Phase 4)
├── sql/01_create_tables.sql             (Phase 5)
├── sql/02_business_analysis.sql         (Phase 5)
├── powerbi/banking_loan_dashboard.pbix  (you build this in Phase 6)
├── screenshots/
├── documentation/  data_dictionary.md, cleaning_log.md, business_insights.md
├── instruction.md
└── README.md
```

## 8. Python setup
```bash
cd Banking-Customer-Loan-Analytics
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install pandas numpy matplotlib seaborn jupyter
```
Download the accepted file from Kaggle (free account needed), then:
```bash
python python/00_make_sample.py path/to/accepted_2007_to_2018Q4.csv.gz
```
This writes about 30,000 randomly chosen real rows to `data/raw/loan_data.csv`. The fixed random seed makes it reproducible.

## 9. Data understanding (Phase 1)
```python
import pandas as pd
df = pd.read_csv("../data/raw/loan_data.csv", low_memory=False)
display(df.head(), df.tail())
print(df.shape)
print(df.columns.tolist())
df.info(verbose=True, show_counts=True)
display(df.isna().mean().mul(100).sort_values(ascending=False))
display(df.describe().T, df.describe(include="object").T)
numeric_cols = df.select_dtypes("number").columns
category_cols = df.select_dtypes(exclude="number").columns
```
Output: `documentation/data_dictionary.md`.

## 10. Data quality assessment (Phase 2)
```python
df.duplicated().sum()
df["id"].duplicated().sum()
df["loan_amnt"].isna().sum()                 # footer/summary text rows
df["loan_status"].value_counts(dropna=False)
df[["annual_inc", "dti", "int_rate"]].describe()
```

## 11. Data cleaning (Phase 2)
| Issue | Rule |
|---|---|
| Non-loan footer rows (no loan data at all) | Remove from the processed copy, log the count |
| Exact duplicates | Inspect, then remove and log |
| Missing income or employment length | Leave income null; label employment "Unknown" |
| Text numbers and dates | Convert types; check how many values fail |
| Extreme income or DTI | Flag and investigate, do not auto-delete |
| Columns mostly empty or not needed | Leave out of the processed file, list them |
| Loan status | Keep every original value |

The raw file is never overwritten. Every decision goes in `documentation/cleaning_log.md`.

## 12. Feature engineering (Phase 3)
```python
df["issue_date"] = pd.to_datetime(df["issue_d"], format="%b-%Y", errors="coerce")
df["issue_year"] = df["issue_date"].dt.year.astype("Int64")
df["issue_month"] = df["issue_date"].dt.month.astype("Int64")
df["term_months"] = df["term"].str.extract(r"(\d+)")[0].astype("Int64")

df["income_category"] = pd.cut(df["annual_inc"],
    [0, 40000, 70000, 100000, 150000, float("inf")], include_lowest=True,
    labels=["<=40K", "40-70K", "70-100K", "100-150K", ">150K"])
df["loan_amount_category"] = pd.cut(df["loan_amnt"],
    [0, 5000, 10000, 20000, 30000, float("inf")],
    labels=["<=5K", "5-10K", "10-20K", "20-30K", ">30K"])

status = df["loan_status"].str.replace(
    "Does not meet the credit policy. Status:", "", regex=False)
df["loan_outcome"] = status.replace({
    "Late (31-120 days)": "Late", "Late (16-30 days)": "Late",
    "In Grace Period": "Grace Period"})
# 1 = charged off, 0 = fully paid, empty = unresolved
df["is_charged_off"] = df["loan_outcome"].map({"Charged Off": 1, "Fully Paid": 0}).astype("Int64")
```
Band edges are analyst choices and will be reviewed against the real distributions. Validate with `pd.crosstab(df["loan_status"], df["loan_outcome"])`.

**Charged-off rate = Charged Off ÷ (Charged Off + Fully Paid).** Current, late and grace-period loans have no final outcome, so they are excluded. `Default`, if present, is reported separately. Recent loans, especially 60-month ones, have had less time to finish, so compare issue years with care.

## 13. Exploratory data analysis (Phase 4)
For each item write: question, code, chart or table, plain-language result, business implication.

1. Loan status distribution
2. Total loan amount
3. Average loan amount
4. Loan amount by grade
5. Interest rate by grade
6. Loan purpose
7. Annual income distribution
8. Outcome by income category
9. Outcome by employment length
10. Outcome by home ownership
11. Monthly issuance
12. Principal received
13. Interest received
14. Charged-off rate by grade
15. Charged-off rate by purpose

```python
import seaborn as sns, matplotlib.pyplot as plt
rate = df.groupby("grade")["is_charged_off"].agg(resolved="count", rate="mean")
sns.barplot(x=rate.index, y=rate["rate"].astype(float) * 100)
plt.ylabel("Charged-off rate (%)"); plt.title("Observed charge-off rate by grade")
plt.savefig("../screenshots/chargeoff_by_grade.png", bbox_inches="tight")
```
Always show the loan count beside a rate. Small groups give unstable rates.

## 14. SQL database setup (Phase 5)
```sql
CREATE DATABASE loan_analytics;
USE loan_analytics;
CREATE TABLE loans (
  id BIGINT PRIMARY KEY,
  loan_amnt DECIMAL(12,2), funded_amnt DECIMAL(12,2), term_months INT,
  int_rate DECIMAL(6,3), grade CHAR(1), emp_length VARCHAR(20),
  home_ownership VARCHAR(20), annual_inc DECIMAL(14,2), income_category VARCHAR(20),
  issue_date DATE, loan_status VARCHAR(80), loan_outcome VARCHAR(30),
  is_charged_off TINYINT NULL, purpose VARCHAR(40), addr_state CHAR(2),
  dti DECIMAL(8,2), verification_status VARCHAR(30), application_type VARCHAR(20),
  total_rec_prncp DECIMAL(14,2), total_rec_int DECIMAL(14,2), recoveries DECIMAL(14,2)
);
```
Phase 5 will provide an import script that loads empty values as `NULL` (not 0).

## 15. SQL business questions
`AVG(is_charged_off)` skips `NULL`, so unresolved loans are left out of the rate automatically. Each query's result will be interpreted in Phase 5, after it has been run.

```sql
-- Q1-3  Size of the book: records, requested, funded
SELECT COUNT(*) records, SUM(loan_amnt) requested, SUM(funded_amnt) funded FROM loans;
-- Q4  Status mix, as a share of all loans
SELECT loan_status, COUNT(*) n, ROUND(100*COUNT(*)/SUM(COUNT(*)) OVER(),2) pct
FROM loans GROUP BY loan_status ORDER BY n DESC;
-- Q5-7, 9, 12, 13  Size, price, risk, income and receipts by grade
SELECT grade, COUNT(*) n, AVG(loan_amnt) avg_loan, AVG(int_rate) avg_rate,
       100*AVG(is_charged_off) co_rate, COUNT(is_charged_off) resolved,
       AVG(annual_inc) avg_income, SUM(total_rec_prncp) principal, SUM(total_rec_int) interest
FROM loans GROUP BY grade ORDER BY grade;
-- Q8  Where the money goes
SELECT purpose, COUNT(*) n, SUM(loan_amnt) amount FROM loans GROUP BY purpose ORDER BY amount DESC;
-- Q10  Borrowers by employment length
SELECT emp_length, COUNT(*) n FROM loans GROUP BY emp_length ORDER BY n DESC;
-- Q11  Monthly issuance trend
SELECT DATE_FORMAT(issue_date,'%Y-%m') mth, COUNT(*) n, SUM(funded_amnt) funded
FROM loans GROUP BY mth ORDER BY mth;
-- Q14  Outcomes by home ownership
SELECT home_ownership, loan_outcome, COUNT(*) n FROM loans
GROUP BY home_ownership, loan_outcome ORDER BY home_ownership, n DESC;
-- Q15  Charge-off rate by income band
SELECT income_category, COUNT(is_charged_off) resolved, 100*AVG(is_charged_off) co_rate
FROM loans GROUP BY income_category;

-- A1  Does longer term go with more charge-offs?
SELECT term_months, COUNT(is_charged_off) resolved, 100*AVG(is_charged_off) co_rate FROM loans GROUP BY term_months;
-- A2  Outcomes by issue year (vintage), with share still unresolved
SELECT YEAR(issue_date) yr, COUNT(*) n, 100*AVG(is_charged_off) co_rate,
       100*AVG(is_charged_off IS NULL) unresolved_pct FROM loans GROUP BY yr ORDER BY yr;
-- A3  Riskiest purposes with enough volume
SELECT purpose, COUNT(is_charged_off) resolved, 100*AVG(is_charged_off) co_rate
FROM loans GROUP BY purpose HAVING resolved >= 100 ORDER BY co_rate DESC;
-- A4  State concentration
SELECT addr_state, COUNT(*) n, SUM(funded_amnt) funded FROM loans GROUP BY addr_state ORDER BY funded DESC LIMIT 10;
-- A5  Does debt burden matter?
SELECT CASE WHEN dti IS NULL THEN 'Unknown' WHEN dti<10 THEN '<10' WHEN dti<20 THEN '10-20'
            WHEN dti<30 THEN '20-30' ELSE '30+' END dti_band,
       COUNT(is_charged_off) resolved, 100*AVG(is_charged_off) co_rate FROM loans GROUP BY dti_band;
-- A6  Outcomes by income verification
SELECT verification_status, COUNT(is_charged_off) resolved, 100*AVG(is_charged_off) co_rate
FROM loans GROUP BY verification_status;
-- A7  Individual vs joint
SELECT application_type, COUNT(is_charged_off) resolved, 100*AVG(is_charged_off) co_rate
FROM loans GROUP BY application_type;
-- A8  Cash result on finished loans (ignores fees, costs and time value)
SELECT grade, SUM(total_rec_prncp + total_rec_int + recoveries - funded_amnt) net_cash
FROM loans WHERE is_charged_off IS NOT NULL GROUP BY grade ORDER BY grade;
-- A9  Money recovered on charged-off loans
SELECT grade, 100*SUM(recoveries)/NULLIF(SUM(funded_amnt-total_rec_prncp),0) recovery_pct
FROM loans WHERE is_charged_off=1 GROUP BY grade ORDER BY grade;
-- A10  Late and grace-period exposure
SELECT grade, COUNT(*) n, SUM(funded_amnt-total_rec_prncp) outstanding
FROM loans WHERE loan_outcome IN ('Late','Grace Period') GROUP BY grade ORDER BY grade;
```

## 16. Power BI data modelling (Phase 6)
Load the cleaned CSV as `loans`. Add a date table and relate `Date[Date]` to `loans[issue_date]` (one to many):
```dax
Date = ADDCOLUMNS(CALENDAR(MIN(loans[issue_date]), MAX(loans[issue_date])),
    "Year", YEAR([Date]), "Month", DATE(YEAR([Date]), MONTH([Date]), 1))
```
Mark it as the date table.

## 17. DAX measures
```dax
Loan Records = COUNTROWS(loans)
Requested Amount = SUM(loans[loan_amnt])
Funded Amount = SUM(loans[funded_amnt])
Avg Loan Amount = AVERAGE(loans[loan_amnt])
Avg Interest Rate = DIVIDE(AVERAGE(loans[int_rate]), 100)
Charged Off Loans = CALCULATE([Loan Records], loans[loan_outcome] = "Charged Off")
Fully Paid Loans = CALCULATE([Loan Records], loans[loan_outcome] = "Fully Paid")
Current Loans = CALCULATE([Loan Records], loans[loan_outcome] = "Current")
Late Loans = CALCULATE([Loan Records], loans[loan_outcome] = "Late")
Charged Off Rate = DIVIDE([Charged Off Loans], [Charged Off Loans] + [Fully Paid Loans])
Principal Received = SUM(loans[total_rec_prncp])
Interest Received = SUM(loans[total_rec_int])
```
Format rates as percentages.

## 18. Dashboard design
Build each visual by choosing its type in the Visualizations pane, then dragging fields into the wells shown.

| Page | Visual | Type | Axis / Legend | Values |
|---|---|---|---|---|
| 1 Executive | 6 KPIs | Card | none | Loan Records, Requested, Funded, Avg Loan, Avg Rate, Charged Off Rate |
| 1 | Status | Bar | loan_status | Loan Records |
| 1 | Issuance | Line | Date[Month] | Funded Amount |
| 1 | By grade | Column | grade | Requested Amount |
| 1 | Purpose | Bar | purpose | Requested Amount |
| 2 Borrower | Income | Column | income_category | Loan Records |
| 2 | Employment | Bar | emp_length | Loan Records |
| 2 | Ownership | Donut | home_ownership (legend) | Loan Records |
| 2 | Purpose | Bar | purpose | Loan Records |
| 2 | Amount by income | Column | income_category | Avg Loan Amount |
| 3 Performance | 4 KPIs | Card | none | Fully Paid, Charged Off, Current, Late |
| 3 | Principal vs interest | Clustered column | grade | Principal Received, Interest Received |
| 3 | Outcomes by year | 100% stacked column | Date[Year], legend loan_outcome | Loan Records |
| 4 Risk | Rate by grade | Column | grade | Charged Off Rate |
| 4 | Rate by purpose | Bar | purpose | Charged Off Rate |
| 4 | Price by grade | Line | grade | Avg Interest Rate |
| 4 | Income outcomes | 100% stacked column | income_category, legend loan_outcome | Loan Records |
| 4 | Employment outcomes | 100% stacked bar | emp_length, legend loan_outcome | Loan Records |

**Filters:** slicers for Year, grade, term_months and purpose.
**Formatting:** one theme, clear question-style titles, data labels on key bars, sort by value (grade A to G, income bands in order using a sort column), tooltips showing loan count, and a footnote "Sample of Lending Club loans, 2007-2018".

## 19. Business insights (Phase 7)
Written only from your results. For each: finding, number, loan count, implication, caveat.

## 20. Business recommendations
Tie each recommendation to a finding, say what to monitor, and avoid claiming cause.

## 21. Data validation
- Row counts match across pandas, MySQL and Power BI.
- Total requested and funded amounts match in all three.
- Charged-off rate by grade matches in all three.
- `loan_status` counts are unchanged by cleaning (apart from removed non-loan rows).

## 22. GitHub upload (Phase 8)
```bash
git init
git add .
git commit -m "Banking customer and loan analytics project"
git branch -M main
git remote add origin https://github.com/<username>/Banking-Customer-Loan-Analytics.git
git push -u origin main
```
`.gitignore` keeps data files out of the repository. Check `git status` before committing.

## 23. Final deliverables
Three notebooks, two SQL files, PBIX, screenshots, three documentation files, instruction.md, README.md.

## 24. Completion checklist
- [ ] Dataset sample created and uploaded
- [ ] Columns verified, instruction.md updated to v1.0
- [ ] Phase 1 data understanding
- [ ] Phase 2 cleaning
- [ ] Phase 3 features
- [ ] Phase 4 EDA
- [ ] Phase 5 SQL
- [ ] Phase 6 Power BI
- [ ] Phase 7 insights
- [ ] Phase 8 GitHub
