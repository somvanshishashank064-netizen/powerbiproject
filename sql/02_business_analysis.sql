-- Phase 5: MySQL 8 Business Analysis & Data Validation Queries
-- Banking Customer & Loan Analytics (30,000-row Lending Club sample)
-- Note: AVG(is_charged_off) automatically ignores NULL (unresolved loans: Current, Late, Grace Period, Default),
-- computing Charged Off / (Charged Off + Fully Paid).

USE loan_analytics;

-- ============================================================================
-- CORE PORTFOLIO & BORROWER QUESTIONS (Q1 - Q15)
-- ============================================================================

-- Q1-Q3: Size of the book (records, requested, funded)
-- Sample result: 30,000 records | $451,592,875.00 requested | $451,422,400.00 funded
SELECT
    COUNT(*) AS records,
    SUM(loan_amnt) AS requested,
    SUM(funded_amnt) AS funded
FROM loans;

-- Q4: Loan status mix as a share of all loans
SELECT
    loan_status,
    COUNT(*) AS n,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM loans
GROUP BY loan_status
ORDER BY n DESC;

-- Q5-Q7, Q9, Q12, Q13: Portfolio size, pricing, risk, income, and cash receipts by grade
SELECT
    grade,
    COUNT(*) AS n,
    ROUND(AVG(loan_amnt), 2) AS avg_loan,
    ROUND(AVG(int_rate), 2) AS avg_rate,
    ROUND(100.0 * AVG(is_charged_off), 2) AS co_rate,
    COUNT(is_charged_off) AS resolved,
    ROUND(AVG(annual_inc), 2) AS avg_income,
    ROUND(SUM(total_rec_prncp), 2) AS principal,
    ROUND(SUM(total_rec_int), 2) AS interest
FROM loans
GROUP BY grade
ORDER BY grade;

-- Q8: Where the money goes (loan count and requested amount by purpose)
SELECT
    purpose,
    COUNT(*) AS n,
    SUM(loan_amnt) AS amount
FROM loans
GROUP BY purpose
ORDER BY amount DESC;

-- Q10: Borrowers by employment length
SELECT
    emp_length,
    COUNT(*) AS n
FROM loans
GROUP BY emp_length
ORDER BY n DESC;

-- Q11: Monthly issuance trend (volume and funded amount)
SELECT
    DATE_FORMAT(issue_date, '%Y-%m') AS mth,
    COUNT(*) AS n,
    SUM(funded_amnt) AS funded
FROM loans
GROUP BY mth
ORDER BY mth;

-- Q14: Loan outcomes by home ownership
SELECT
    home_ownership,
    loan_outcome,
    COUNT(*) AS n
FROM loans
GROUP BY home_ownership, loan_outcome
ORDER BY home_ownership, n DESC;

-- Q15: Charge-off rate by income band (ordered logically)
SELECT
    income_category,
    COUNT(*) AS total_loans,
    COUNT(is_charged_off) AS resolved,
    ROUND(100.0 * AVG(is_charged_off), 2) AS co_rate
FROM loans
GROUP BY income_category, income_category_sort
ORDER BY income_category_sort;

-- ============================================================================
-- ADDITIONAL SEGMENTATION & RISK QUESTIONS (A1 - A10)
-- ============================================================================

-- A1: Does longer loan term go with higher charge-off rates?
-- Result: 36-mo = 15.75% (resolved=13,388); 60-mo = 33.86% (resolved=4,395)
SELECT
    term_months,
    COUNT(*) AS total_loans,
    COUNT(is_charged_off) AS resolved,
    ROUND(100.0 * AVG(is_charged_off), 2) AS co_rate
FROM loans
GROUP BY term_months
ORDER BY term_months;

-- A2: Outcomes by origination year (vintage), including unresolved share
-- Caution: 2016 (33.43% unresolved), 2017 (61.50%), 2018 (89.14%) are immature cohorts.
SELECT
    YEAR(issue_date) AS yr,
    COUNT(*) AS n,
    COUNT(is_charged_off) AS resolved,
    ROUND(100.0 * AVG(is_charged_off), 2) AS co_rate,
    ROUND(100.0 * AVG(is_charged_off IS NULL), 2) AS unresolved_pct
FROM loans
GROUP BY yr
ORDER BY yr;

-- A3: Riskiest loan purposes with sufficient resolved volume (>= 100 resolved loans)
SELECT
    purpose,
    COUNT(is_charged_off) AS resolved,
    ROUND(100.0 * AVG(is_charged_off), 2) AS co_rate
FROM loans
GROUP BY purpose
HAVING resolved >= 100
ORDER BY co_rate DESC;

-- A4: Geographic concentration (top 10 states by funded amount)
SELECT
    addr_state,
    COUNT(*) AS n,
    SUM(funded_amnt) AS funded
FROM loans
GROUP BY addr_state
ORDER BY funded DESC
LIMIT 10;

-- A5: Charge-off rate by debt-to-income (DTI) band
SELECT
    CASE
        WHEN dti IS NULL THEN 'Unknown'
        WHEN dti < 10 THEN '<10'
        WHEN dti < 20 THEN '10-20'
        WHEN dti < 30 THEN '20-30'
        ELSE '30+'
    END AS dti_band,
    COUNT(is_charged_off) AS resolved,
    ROUND(100.0 * AVG(is_charged_off), 2) AS co_rate
FROM loans
GROUP BY dti_band
ORDER BY co_rate;

-- A6: Outcomes by income verification status
SELECT
    verification_status,
    COUNT(is_charged_off) AS resolved,
    ROUND(100.0 * AVG(is_charged_off), 2) AS co_rate
FROM loans
GROUP BY verification_status
ORDER BY co_rate;

-- A7: Individual vs. joint applications
SELECT
    application_type,
    COUNT(*) AS total_loans,
    COUNT(is_charged_off) AS resolved,
    ROUND(100.0 * AVG(is_charged_off), 2) AS co_rate
FROM loans
GROUP BY application_type;

-- A8: Net cash result on resolved loans by grade (ignores servicing fees, operating costs, time value)
SELECT
    grade,
    COUNT(*) AS resolved,
    ROUND(SUM(total_rec_prncp + total_rec_int + recoveries - funded_amnt), 2) AS net_cash
FROM loans
WHERE is_charged_off IS NOT NULL
GROUP BY grade
ORDER BY grade;

-- A9: Post-charge-off recovery share of unpaid principal by grade
SELECT
    grade,
    COUNT(*) AS charged_off_loans,
    ROUND(100.0 * SUM(recoveries) / NULLIF(SUM(funded_amnt - total_rec_prncp), 0), 2) AS recovery_pct
FROM loans
WHERE is_charged_off = 1
GROUP BY grade
ORDER BY grade;

-- A10: Current late and grace-period principal exposure by grade
SELECT
    grade,
    COUNT(*) AS n,
    ROUND(SUM(funded_amnt - total_rec_prncp), 2) AS outstanding
FROM loans
WHERE loan_outcome IN ('Late', 'Grace Period')
GROUP BY grade
ORDER BY grade;

-- ============================================================================
-- CROSS-TOOL DATA VALIDATION CHECKS (Section 21)
-- ============================================================================

-- V1: Overall portfolio totals check (compare with pandas & Power BI KPIs)
SELECT
    COUNT(*) AS total_rows,
    SUM(loan_amnt) AS total_requested,
    SUM(funded_amnt) AS total_funded,
    ROUND(AVG(loan_amnt), 2) AS avg_loan_amnt,
    ROUND(AVG(int_rate), 4) AS avg_int_rate,
    SUM(CASE WHEN loan_outcome = 'Fully Paid' THEN 1 ELSE 0 END) AS fully_paid_loans,
    SUM(CASE WHEN loan_outcome = 'Charged Off' THEN 1 ELSE 0 END) AS charged_off_loans,
    SUM(CASE WHEN loan_outcome = 'Current' THEN 1 ELSE 0 END) AS current_loans,
    SUM(CASE WHEN loan_outcome = 'Late' THEN 1 ELSE 0 END) AS late_loans,
    ROUND(100.0 * AVG(is_charged_off), 4) AS charged_off_rate_pct
FROM loans;
