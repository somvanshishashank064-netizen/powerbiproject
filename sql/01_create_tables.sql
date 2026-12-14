-- Phase 5: MySQL 8 Database Setup & CSV Import Script
-- Banking Customer & Loan Analytics (30,000-row Lending Club sample)
-- Empty CSV values are explicitly loaded as NULL (never coerced to 0).

CREATE DATABASE IF NOT EXISTS loan_analytics
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE loan_analytics;

DROP TABLE IF EXISTS loans;

CREATE TABLE loans (
    id                        BIGINT PRIMARY KEY,
    loan_amnt                 DECIMAL(12,2) NULL,
    funded_amnt               DECIMAL(12,2) NULL,
    term_months               INT NULL,
    int_rate                  DECIMAL(6,3) NULL,
    installment               DECIMAL(10,2) NULL,
    grade                     CHAR(1) NULL,
    sub_grade                 VARCHAR(4) NULL,
    emp_length                VARCHAR(20) NULL,
    emp_length_sort           INT NULL,
    home_ownership            VARCHAR(20) NULL,
    annual_inc                DECIMAL(14,2) NULL,
    income_category           VARCHAR(20) NULL,
    income_category_sort      INT NULL,
    loan_amount_category      VARCHAR(20) NULL,
    loan_amount_category_sort INT NULL,
    issue_date                DATE NULL,
    issue_year                INT NULL,
    issue_month               INT NULL,
    loan_status               VARCHAR(80) NULL,
    loan_outcome              VARCHAR(30) NULL,
    is_charged_off            TINYINT NULL,
    purpose                   VARCHAR(40) NULL,
    addr_state                CHAR(2) NULL,
    dti                       DECIMAL(8,2) NULL,
    verification_status       VARCHAR(30) NULL,
    application_type          VARCHAR(20) NULL,
    total_pymnt               DECIMAL(14,2) NULL,
    total_rec_prncp           DECIMAL(14,2) NULL,
    total_rec_int             DECIMAL(14,2) NULL,
    recoveries                DECIMAL(14,2) NULL,
    INDEX idx_loans_issue_date (issue_date),
    INDEX idx_loans_grade (grade),
    INDEX idx_loans_outcome (loan_outcome),
    INDEX idx_loans_purpose (purpose),
    INDEX idx_loans_income_cat (income_category)
);

-- Import cleaned_loan_data.csv into loans, preserving blank numeric/text fields as NULL.
-- Note: If LOCAL INFILE is disabled on your MySQL server, enable it for the session:
--   SET GLOBAL local_infile = 1;
-- and launch client with: mysql --local-infile=1 -u <user> -p loan_analytics < sql/01_create_tables.sql

LOAD DATA LOCAL INFILE 'data/processed/cleaned_loan_data.csv'
INTO TABLE loans
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    @id, @loan_amnt, @funded_amnt, @term_months, @int_rate, @installment,
    @grade, @sub_grade, @emp_length, @emp_length_sort, @home_ownership,
    @annual_inc, @income_category, @income_category_sort,
    @loan_amount_category, @loan_amount_category_sort,
    @issue_date, @issue_year, @issue_month,
    @loan_status, @loan_outcome, @is_charged_off,
    @purpose, @addr_state, @dti, @verification_status, @application_type,
    @total_pymnt, @total_rec_prncp, @total_rec_int, @recoveries
)
SET
    id                        = NULLIF(TRIM(@id), ''),
    loan_amnt                 = NULLIF(TRIM(@loan_amnt), ''),
    funded_amnt               = NULLIF(TRIM(@funded_amnt), ''),
    term_months               = NULLIF(TRIM(@term_months), ''),
    int_rate                  = NULLIF(TRIM(@int_rate), ''),
    installment               = NULLIF(TRIM(@installment), ''),
    grade                     = NULLIF(TRIM(@grade), ''),
    sub_grade                 = NULLIF(TRIM(@sub_grade), ''),
    emp_length                = NULLIF(TRIM(@emp_length), ''),
    emp_length_sort           = NULLIF(TRIM(@emp_length_sort), ''),
    home_ownership            = NULLIF(TRIM(@home_ownership), ''),
    annual_inc                = NULLIF(TRIM(@annual_inc), ''),
    income_category           = NULLIF(TRIM(@income_category), ''),
    income_category_sort      = NULLIF(TRIM(@income_category_sort), ''),
    loan_amount_category      = NULLIF(TRIM(@loan_amount_category), ''),
    loan_amount_category_sort = NULLIF(TRIM(@loan_amount_category_sort), ''),
    issue_date                = NULLIF(TRIM(@issue_date), ''),
    issue_year                = NULLIF(TRIM(@issue_year), ''),
    issue_month               = NULLIF(TRIM(@issue_month), ''),
    loan_status               = NULLIF(TRIM(@loan_status), ''),
    loan_outcome              = NULLIF(TRIM(@loan_outcome), ''),
    is_charged_off            = NULLIF(TRIM(@is_charged_off), ''),
    purpose                   = NULLIF(TRIM(@purpose), ''),
    addr_state                = NULLIF(TRIM(@addr_state), ''),
    dti                       = NULLIF(TRIM(@dti), ''),
    verification_status       = NULLIF(TRIM(@verification_status), ''),
    application_type          = NULLIF(TRIM(@application_type), ''),
    total_pymnt               = NULLIF(TRIM(@total_pymnt), ''),
    total_rec_prncp           = NULLIF(TRIM(@total_rec_prncp), ''),
    total_rec_int             = NULLIF(TRIM(@total_rec_int), ''),
    recoveries                = NULLIF(TRIM(REPLACE(@recoveries, '\r', '')), '');
