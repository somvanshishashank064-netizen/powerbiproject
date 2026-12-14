# Data Dictionary

Verified against data/raw/loan_data.csv (**30,000 rows × 151 columns**, sampled from Lending Club ccepted_2007_to_2018Q4.csv.gz) and data/processed/cleaned_loan_data.csv (**30,000 rows × 31 columns**).

## 1. Core & Engineered Columns Used in SQL & Power BI (cleaned_loan_data.csv)

| Column | Source | Data Type | Non-Null Count | Null % | Meaning |
|---|---|---|---:|---:|---|
| id | Raw (Verified) | int64 | 30,000 | 0.00% | Unique Lending Club loan identifier |
| loan_amnt | Raw (Verified) | float64 | 30,000 | 0.00% | Listed amount of the loan applied for by the borrower ($) |
| funded_amnt | Raw (Verified) | float64 | 30,000 | 0.00% | Total amount committed to that loan at that point in time ($) |
| term_months | Engineered | int64 | 30,000 | 0.00% | Engineered integer repayment period extracted from term (36 or 60) |
| int_rate | Raw (Verified) | float64 | 30,000 | 0.00% | Interest rate on the loan (%) |
| installment | Raw (Verified) | float64 | 30,000 | 0.00% | Monthly payment owed by the borrower if the loan originates ($) |
| grade | Raw (Verified) | str | 30,000 | 0.00% | Lending Club assigned loan risk grade (A = lowest risk, G = highest) |
| sub_grade | Raw (Verified) | str | 30,000 | 0.00% | Lending Club assigned loan risk subgrade (A1–G5) |
| emp_length | Raw (Verified) | str | 30,000 | 0.00% | Employment length in years (< 1 year through 10+ years) |
| emp_length_sort | Engineered | int64 | 30,000 | 0.00% | Sort helper (1–12) ordering emp_length from < 1 year to 10+ years and Unknown |
| home_ownership | Raw (Verified) | str | 30,000 | 0.00% | Borrower home ownership status (MORTGAGE, RENT, OWN, ANY, NONE, OTHER) |
| annual_inc | Raw (Verified) | float64 | 30,000 | 0.00% | Self-reported annual income provided by borrower during registration ($) |
| income_category | Engineered | str | 30,000 | 0.00% | Banded annual_inc: <=40K, 40-70K, 70-100K, 100-150K, >150K |
| income_category_sort | Engineered | int64 | 30,000 | 0.00% | Sort helper (1–5) for income_category |
| loan_amount_category | Engineered | str | 30,000 | 0.00% | Banded loan_amnt: <=5K, 5-10K, 10-20K, 20-30K, >30K |
| loan_amount_category_sort | Engineered | int64 | 30,000 | 0.00% | Sort helper (1–5) for loan_amount_category |
| issue_date | Engineered | str | 30,000 | 0.00% | Parsed ISO date (YYYY-MM-DD, first of issue month) from issue_d |
| issue_year | Engineered | int64 | 30,000 | 0.00% | Integer origination year extracted from issue_date (2007–2018) |
| issue_month | Engineered | int64 | 30,000 | 0.00% | Integer origination month (1–12) extracted from issue_date |
| loan_status | Raw (Verified) | str | 30,000 | 0.00% | Current status of the loan at dataset snapshot |
| loan_outcome | Engineered | str | 30,000 | 0.00% | Standardized outcome grouping (Fully Paid, Current, Charged Off, Late, Grace Period, Default) |
| is_charged_off | Engineered | float64 | 17,783 | 40.72% | Binary outcome flag for resolved loans: 1 = Charged Off, 0 = Fully Paid, NULL = unresolved |
| purpose | Raw (Verified) | str | 30,000 | 0.00% | Category provided by the borrower for the loan request |
| addr_state | Raw (Verified) | str | 30,000 | 0.00% | US state provided by the borrower in the loan application |
| dti | Raw (Verified) | float64 | 29,970 | 0.10% | Ratio of borrower total monthly debt payments to self-reported monthly income (%) |
| verification_status | Raw (Verified) | str | 30,000 | 0.00% | Indicates if income was verified by Lending Club, not verified, or source verified |
| application_type | Raw (Verified) | str | 30,000 | 0.00% | Indicates whether the loan is an individual application or a joint application |
| total_pymnt | Raw (Verified) | float64 | 30,000 | 0.00% | Payments received to date for total amount funded ($) |
| total_rec_prncp | Raw (Verified) | float64 | 30,000 | 0.00% | Principal received to date ($) |
| total_rec_int | Raw (Verified) | float64 | 30,000 | 0.00% | Interest received to date ($) |
| recoveries | Raw (Verified) | float64 | 30,000 | 0.00% | Post charge-off gross recovery ($) |

## 2. Full Raw Dataset Inventory (data/raw/loan_data.csv — All 151 Columns)

| # | Column | Raw Dtype | Non-Null Count | Null % | Sample Non-Null Value |
|---:|---|---|---:|---:|---|
| 1 | id | int64 | 30,000 | 0.00% | 63957998 |
| 2 | member_id | float64 | 0 | 100.00% | — |
| 3 | loan_amnt | float64 | 30,000 | 0.00% | 14400.0 |
| 4 | funded_amnt | float64 | 30,000 | 0.00% | 14400.0 |
| 5 | funded_amnt_inv | float64 | 30,000 | 0.00% | 14400.0 |
| 6 | term | str | 30,000 | 0.00% |  60 months |
| 7 | int_rate | float64 | 30,000 | 0.00% | 16.55 |
| 8 | installment | float64 | 30,000 | 0.00% | 354.41 |
| 9 | grade | str | 30,000 | 0.00% | D |
| 10 | sub_grade | str | 30,000 | 0.00% | D2 |
| 11 | emp_title | str | 27,817 | 7.28% | CPL |
| 12 | emp_length | str | 28,064 | 6.45% | 3 years |
| 13 | home_ownership | str | 30,000 | 0.00% | OWN |
| 14 | annual_inc | float64 | 30,000 | 0.00% | 45204.0 |
| 15 | verification_status | str | 30,000 | 0.00% | Source Verified |
| 16 | issue_d | str | 30,000 | 0.00% | Nov-2015 |
| 17 | loan_status | str | 30,000 | 0.00% | Current |
| 18 | pymnt_plan | str | 30,000 | 0.00% | n |
| 19 | url | str | 30,000 | 0.00% | https://lendingclub.com/browse/loanDetai |
| 20 | desc | str | 1,637 | 94.54% |   |
| 21 | purpose | str | 30,000 | 0.00% | debt_consolidation |
| 22 | title | str | 29,652 | 1.16% | Debt consolidation |
| 23 | zip_code | str | 30,000 | 0.00% | 799xx |
| 24 | addr_state | str | 30,000 | 0.00% | TX |
| 25 | dti | float64 | 29,970 | 0.10% | 27.42 |
| 26 | delinq_2yrs | float64 | 30,000 | 0.00% | 0.0 |
| 27 | earliest_cr_line | str | 30,000 | 0.00% | Aug-2012 |
| 28 | fico_range_low | float64 | 30,000 | 0.00% | 680.0 |
| 29 | fico_range_high | float64 | 30,000 | 0.00% | 684.0 |
| 30 | inq_last_6mths | float64 | 30,000 | 0.00% | 0.0 |
| 31 | mths_since_last_delinq | float64 | 14,679 | 51.07% | 65.0 |
| 32 | mths_since_last_record | float64 | 4,683 | 84.39% | 97.0 |
| 33 | open_acc | float64 | 30,000 | 0.00% | 8.0 |
| 34 | pub_rec | float64 | 30,000 | 0.00% | 0.0 |
| 35 | revol_bal | float64 | 30,000 | 0.00% | 7679.0 |
| 36 | revol_util | float64 | 29,981 | 0.06% | 48.9 |
| 37 | total_acc | float64 | 30,000 | 0.00% | 11.0 |
| 38 | initial_list_status | str | 30,000 | 0.00% | w |
| 39 | out_prncp | float64 | 30,000 | 0.00% | 6157.28 |
| 40 | out_prncp_inv | float64 | 30,000 | 0.00% | 6157.28 |
| 41 | total_pymnt | float64 | 30,000 | 0.00% | 14163.16 |
| 42 | total_pymnt_inv | float64 | 30,000 | 0.00% | 14163.16 |
| 43 | total_rec_prncp | float64 | 30,000 | 0.00% | 8242.72 |
| 44 | total_rec_int | float64 | 30,000 | 0.00% | 5920.44 |
| 45 | total_rec_late_fee | float64 | 30,000 | 0.00% | 0.0 |
| 46 | recoveries | float64 | 30,000 | 0.00% | 0.0 |
| 47 | collection_recovery_fee | float64 | 30,000 | 0.00% | 0.0 |
| 48 | last_pymnt_d | str | 29,976 | 0.08% | Mar-2019 |
| 49 | last_pymnt_amnt | float64 | 30,000 | 0.00% | 354.41 |
| 50 | next_pymnt_d | str | 12,245 | 59.18% | Apr-2019 |
| 51 | last_credit_pull_d | str | 30,000 | 0.00% | Mar-2019 |
| 52 | last_fico_range_high | float64 | 30,000 | 0.00% | 679.0 |
| 53 | last_fico_range_low | float64 | 30,000 | 0.00% | 675.0 |
| 54 | collections_12_mths_ex_med | float64 | 29,999 | 0.00% | 0.0 |
| 55 | mths_since_last_major_derog | float64 | 7,781 | 74.06% | 20.0 |
| 56 | policy_code | float64 | 30,000 | 0.00% | 1.0 |
| 57 | application_type | str | 30,000 | 0.00% | Individual |
| 58 | annual_inc_joint | float64 | 1,624 | 94.59% | 126934.16 |
| 59 | dti_joint | float64 | 1,624 | 94.59% | 16.18 |
| 60 | verification_status_joint | str | 1,552 | 94.83% | Not Verified |
| 61 | acc_now_delinq | float64 | 30,000 | 0.00% | 0.0 |
| 62 | tot_coll_amt | float64 | 29,096 | 3.01% | 0.0 |
| 63 | tot_cur_bal | float64 | 29,096 | 3.01% | 162996.0 |
| 64 | open_acc_6m | float64 | 18,512 | 38.29% | 1.0 |
| 65 | open_act_il | float64 | 18,512 | 38.29% | 5.0 |
| 66 | open_il_12m | float64 | 18,512 | 38.29% | 1.0 |
| 67 | open_il_24m | float64 | 18,512 | 38.29% | 5.0 |
| 68 | mths_since_rcnt_il | float64 | 17,912 | 40.29% | 7.0 |
| 69 | total_bal_il | float64 | 18,512 | 38.29% | 77619.0 |
| 70 | il_util | float64 | 15,808 | 47.31% | 84.0 |
| 71 | open_rv_12m | float64 | 18,512 | 38.29% | 2.0 |
| 72 | open_rv_24m | float64 | 18,512 | 38.29% | 2.0 |
| 73 | max_bal_bc | float64 | 18,512 | 38.29% | 1561.0 |
| 74 | all_util | float64 | 18,509 | 38.30% | 82.0 |
| 75 | total_rev_hi_lim | float64 | 29,096 | 3.01% | 15700.0 |
| 76 | inq_fi | float64 | 18,512 | 38.29% | 0.0 |
| 77 | total_cu_tl | float64 | 18,512 | 38.29% | 3.0 |
| 78 | inq_last_12m | float64 | 18,512 | 38.29% | 0.0 |
| 79 | acc_open_past_24mths | float64 | 29,356 | 2.15% | 7.0 |
| 80 | avg_cur_bal | float64 | 29,096 | 3.01% | 20375.0 |
| 81 | bc_open_to_buy | float64 | 29,051 | 3.16% | 5168.0 |
| 82 | bc_util | float64 | 29,035 | 3.22% | 49.8 |
| 83 | chargeoff_within_12_mths | float64 | 29,999 | 0.00% | 0.0 |
| 84 | delinq_amnt | float64 | 30,000 | 0.00% | 0.0 |
| 85 | mo_sin_old_il_acct | float64 | 28,174 | 6.09% | 26.0 |
| 86 | mo_sin_old_rev_tl_op | float64 | 29,096 | 3.01% | 38.0 |
| 87 | mo_sin_rcnt_rev_tl_op | float64 | 29,096 | 3.01% | 3.0 |
| 88 | mo_sin_rcnt_tl | float64 | 29,096 | 3.01% | 1.0 |
| 89 | mort_acc | float64 | 29,356 | 2.15% | 1.0 |
| 90 | mths_since_recent_bc | float64 | 29,071 | 3.10% | 3.0 |
| 91 | mths_since_recent_bc_dlq | float64 | 6,896 | 77.01% | 20.0 |
| 92 | mths_since_recent_inq | float64 | 26,142 | 12.86% | 10.0 |
| 93 | mths_since_recent_revol_delinq | float64 | 9,792 | 67.36% | 20.0 |
| 94 | num_accts_ever_120_pd | float64 | 29,096 | 3.01% | 0.0 |
| 95 | num_actv_bc_tl | float64 | 29,096 | 3.01% | 3.0 |
| 96 | num_actv_rev_tl | float64 | 29,096 | 3.01% | 5.0 |
| 97 | num_bc_sats | float64 | 29,245 | 2.52% | 3.0 |
| 98 | num_bc_tl | float64 | 29,096 | 3.01% | 3.0 |
| 99 | num_il_tl | float64 | 29,096 | 3.01% | 5.0 |
| 100 | num_op_rev_tl | float64 | 29,096 | 3.01% | 5.0 |
| 101 | num_rev_accts | float64 | 29,096 | 3.01% | 5.0 |
| 102 | num_rev_tl_bal_gt_0 | float64 | 29,096 | 3.01% | 5.0 |
| 103 | num_sats | float64 | 29,245 | 2.52% | 8.0 |
| 104 | num_tl_120dpd_2m | float64 | 28,019 | 6.60% | 0.0 |
| 105 | num_tl_30dpd | float64 | 29,096 | 3.01% | 0.0 |
| 106 | num_tl_90g_dpd_24m | float64 | 29,096 | 3.01% | 0.0 |
| 107 | num_tl_op_past_12m | float64 | 29,096 | 3.01% | 6.0 |
| 108 | pct_tl_nvr_dlq | float64 | 29,096 | 3.01% | 100.0 |
| 109 | percent_bc_gt_75 | float64 | 29,045 | 3.18% | 33.3 |
| 110 | pub_rec_bankruptcies | float64 | 29,981 | 0.06% | 0.0 |
| 111 | tax_liens | float64 | 30,000 | 0.00% | 0.0 |
| 112 | tot_hi_cred_lim | float64 | 29,096 | 3.01% | 172728.0 |
| 113 | total_bal_ex_mort | float64 | 29,356 | 2.15% | 37147.0 |
| 114 | total_bc_limit | float64 | 29,356 | 2.15% | 10300.0 |
| 115 | total_il_high_credit_limit | float64 | 29,096 | 3.01% | 29392.0 |
| 116 | revol_bal_joint | float64 | 1,439 | 95.20% | 57826.0 |
| 117 | sec_app_fico_range_low | float64 | 1,439 | 95.20% | 685.0 |
| 118 | sec_app_fico_range_high | float64 | 1,439 | 95.20% | 689.0 |
| 119 | sec_app_earliest_cr_line | str | 1,439 | 95.20% | Aug-1990 |
| 120 | sec_app_inq_last_6mths | float64 | 1,439 | 95.20% | 0.0 |
| 121 | sec_app_mort_acc | float64 | 1,439 | 95.20% | 2.0 |
| 122 | sec_app_open_acc | float64 | 1,439 | 95.20% | 14.0 |
| 123 | sec_app_revol_util | float64 | 1,422 | 95.26% | 74.6 |
| 124 | sec_app_open_act_il | float64 | 1,439 | 95.20% | 2.0 |
| 125 | sec_app_num_rev_accts | float64 | 1,439 | 95.20% | 12.0 |
| 126 | sec_app_chargeoff_within_12_mths | float64 | 1,439 | 95.20% | 0.0 |
| 127 | sec_app_collections_12_mths_ex_med | float64 | 1,439 | 95.20% | 0.0 |
| 128 | sec_app_mths_since_last_major_derog | float64 | 443 | 98.52% | 64.0 |
| 129 | hardship_flag | str | 30,000 | 0.00% | N |
| 130 | hardship_type | str | 159 | 99.47% | INTEREST ONLY-3 MONTHS DEFERRAL |
| 131 | hardship_reason | str | 159 | 99.47% | NATURAL_DISASTER |
| 132 | hardship_status | str | 159 | 99.47% | COMPLETED |
| 133 | deferral_term | float64 | 159 | 99.47% | 3.0 |
| 134 | hardship_amount | float64 | 159 | 99.47% | 62.19 |
| 135 | hardship_start_date | str | 159 | 99.47% | Sep-2017 |
| 136 | hardship_end_date | str | 159 | 99.47% | Dec-2017 |
| 137 | payment_plan_start_date | str | 159 | 99.47% | Sep-2017 |
| 138 | hardship_length | float64 | 159 | 99.47% | 3.0 |
| 139 | hardship_dpd | float64 | 159 | 99.47% | 0.0 |
| 140 | hardship_loan_status | str | 159 | 99.47% | Current |
| 141 | orig_projected_additional_accrued_interest | float64 | 130 | 99.57% | 186.57 |
| 142 | hardship_payoff_balance_amount | float64 | 159 | 99.47% | 4132.64 |
| 143 | hardship_last_payment_amount | float64 | 159 | 99.47% | 326.31 |
| 144 | disbursement_method | str | 30,000 | 0.00% | Cash |
| 145 | debt_settlement_flag | str | 30,000 | 0.00% | N |
| 146 | debt_settlement_flag_date | str | 476 | 98.41% | May-2018 |
| 147 | settlement_status | str | 476 | 98.41% | ACTIVE |
| 148 | settlement_date | str | 476 | 98.41% | May-2018 |
| 149 | settlement_amount | float64 | 476 | 98.41% | 4163.0 |
| 150 | settlement_percentage | float64 | 476 | 98.41% | 45.0 |
| 151 | settlement_term | float64 | 476 | 98.41% | 16.0 |
