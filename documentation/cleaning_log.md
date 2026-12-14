# Data Cleaning & Feature Engineering Log

**Pipeline script:** `python/build_cleaned_data.py`  
**Raw input (never modified):** `data/raw/loan_data.csv` (`30,000` rows × `151` columns)  
**Processed output:** `data/processed/cleaned_loan_data.csv` (`30,000` rows × `31` columns)

## 1. Data Quality Assessment & Cleaning Rules

| Check / Issue | Observed in Raw Sample | Rule Applied & Outcome |
|---|---:|---|
| Non-loan footer/summary rows (`loan_amnt` is NaN) | `0` rows | Checked with `dropna(subset=["loan_amnt"])`; `0` rows removed |
| Exact duplicate rows | `0` rows | Checked `df.duplicated().sum()`; `0` rows removed |
| Duplicate loan IDs | `0` IDs | Verified `id` is unique across all `30,000` rows |
| Missing `emp_length` | `1,936` rows (`6.45%`) | Labeled `"Unknown"` (preserved in analysis) |
| Missing `annual_inc` | `0` rows | Left nullable in SQL schema; `0` rows missing in sample |
| Zero `annual_inc` | `30` rows (`annual_inc == 0`) | Kept without deletion; assigned to `<=40K` band via `include_lowest=True` |
| Missing `dti` | `30` rows (`0.10%`) | Kept as `NULL` (never coerced to `0`) |
| Extreme `annual_inc` (`> $500,000`) | `45` rows (max `$2,000,000`) | Flagged for awareness; retained without auto-deletion |
| Extreme `dti` (`> 50%` / `> 100%`) | `198` rows `> 50%`; `44` rows `> 100%` (max `999.0`) | Flagged for awareness; retained without auto-deletion |
| Text numbers and dates (`term`, `issue_d`) | `0` parse failures | Parsed `issue_d` (`%b-%Y` → `YYYY-MM-DD`, range `2007-08-01` to `2018-12-01`) and `term` (`36` / `60`) |
| Original `loan_status` values | `9` distinct values | Every original value preserved unchanged |
| Columns mostly empty or out of scope | `131` columns | Excluded from processed CSV (listed in Section 4) |

## 2. Feature Engineering

1. **Date & term parts:** `issue_date` (`YYYY-MM-DD`), `issue_year` (`2007`–`2018`), `issue_month` (`1`–`12`), `term_months` (`36` or `60`).
2. **Income bands (`income_category` + `income_category_sort`):**
   - `<=40K` (`1`), `40-70K` (`2`), `70-100K` (`3`), `100-150K` (`4`), `>150K` (`5`).
3. **Loan amount bands (`loan_amount_category` + `loan_amount_category_sort`):**
   - `<=5K` (`1`), `5-10K` (`2`), `10-20K` (`3`), `20-30K` (`4`), `>30K` (`5`).
4. **Employment length sort (`emp_length_sort`):**
   - `< 1 year` (`1`) through `10+ years` (`11`), `Unknown` (`12`).
5. **Standardized outcome (`loan_outcome` & `is_charged_off`):**
   - Stripped `"Does not meet the credit policy. Status:"` prefix and collapsed `Late (16-30 days)` / `Late (31-120 days)` → `"Late"`, `In Grace Period` → `"Grace Period"`.
   - `is_charged_off`: `1` = `"Charged Off"`, `0` = `"Fully Paid"`, `NULL`/blank = unresolved (`Current`, `Late`, `Grace Period`, `Default`).

## 3. Validation Crosstab (`loan_status` × `loan_outcome`)

| `loan_status` | Charged Off | Current | Default | Fully Paid | Grace Period | Late | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Fully Paid` | 0 | 0 | 0 | 14,168 | 0 | 0 | 14,168 |
| `Current` | 0 | 11,736 | 0 | 0 | 0 | 0 | 11,736 |
| `Charged Off` | 3,587 | 0 | 0 | 0 | 0 | 0 | 3,587 |
| `Late (31-120 days)` | 0 | 0 | 0 | 0 | 0 | 299 | 299 |
| `In Grace Period` | 0 | 0 | 0 | 0 | 129 | 0 | 129 |
| `Late (16-30 days)` | 0 | 0 | 0 | 0 | 0 | 52 | 52 |
| `Does not meet the credit policy. Status:Fully Paid` | 0 | 0 | 0 | 18 | 0 | 0 | 18 |
| `Does not meet the credit policy. Status:Charged Off` | 10 | 0 | 0 | 0 | 0 | 0 | 10 |
| `Default` | 0 | 0 | 1 | 0 | 0 | 0 | 1 |
| **Total** | **3,597** | **11,736** | **1** | **14,186** | **129** | **351** | **30,000** |

**Resolved charge-off rate:** `3,597 / (3,597 + 14,186) = 20.2272%` (`17,783` resolved loans; `12,217` unresolved loans excluded from denominator).

## 4. Excluded Raw Columns (131 Columns Omitted from `cleaned_loan_data.csv`)

Excluded because they are sparse (`44` columns are `>50%` missing, such as secondary/joint-applicant and hardship/settlement fields), redundant text/ID fields (`member_id`, `emp_title`, `url`, `desc`, `title`, `zip_code`), raw text equivalents replaced by typed columns (`term`, `issue_d`), or post-origination credit-bureau snapshots outside the descriptive portfolio scope:

`member_id`, `funded_amnt_inv`, `term`, `emp_title`, `issue_d`, `pymnt_plan`, `url`, `desc`, `title`, `zip_code`, `delinq_2yrs`, `earliest_cr_line`, `fico_range_low`, `fico_range_high`, `inq_last_6mths`, `mths_since_last_delinq`, `mths_since_last_record`, `open_acc`, `pub_rec`, `revol_bal`, `revol_util`, `total_acc`, `initial_list_status`, `out_prncp`, `out_prncp_inv`, `total_pymnt_inv`, `total_rec_late_fee`, `collection_recovery_fee`, `last_pymnt_d`, `last_pymnt_amnt`, `next_pymnt_d`, `last_credit_pull_d`, `last_fico_range_high`, `last_fico_range_low`, `collections_12_mths_ex_med`, `mths_since_last_major_derog`, `policy_code`, `annual_inc_joint`, `dti_joint`, `verification_status_joint`, `acc_now_delinq`, `tot_coll_amt`, `tot_cur_bal`, `open_acc_6m`, `open_act_il`, `open_il_12m`, `open_il_24m`, `mths_since_rcnt_il`, `total_bal_il`, `il_util`, `open_rv_12m`, `open_rv_24m`, `max_bal_bc`, `all_util`, `total_rev_hi_lim`, `inq_fi`, `total_cu_tl`, `inq_last_12m`, `acc_open_past_24mths`, `avg_cur_bal`, `bc_open_to_buy`, `bc_util`, `chargeoff_within_12_mths`, `delinq_amnt`, `mo_sin_old_il_acct`, `mo_sin_old_rev_tl_op`, `mo_sin_rcnt_rev_tl_op`, `mo_sin_rcnt_tl`, `mort_acc`, `mths_since_recent_bc`, `mths_since_recent_bc_dlq`, `mths_since_recent_inq`, `mths_since_recent_revol_delinq`, `num_accts_ever_120_pd`, `num_actv_bc_tl`, `num_actv_rev_tl`, `num_bc_sats`, `num_bc_tl`, `num_il_tl`, `num_op_rev_tl`, `num_rev_accts`, `num_rev_tl_bal_gt_0`, `num_sats`, `num_tl_120dpd_2m`, `num_tl_30dpd`, `num_tl_90g_dpd_24m`, `num_tl_op_past_12m`, `pct_tl_nvr_dlq`, `percent_bc_gt_75`, `pub_rec_bankruptcies`, `tax_liens`, `tot_hi_cred_lim`, `total_bal_ex_mort`, `total_bc_limit`, `total_il_high_credit_limit`, `revol_bal_joint`, `sec_app_fico_range_low`, `sec_app_fico_range_high`, `sec_app_earliest_cr_line`, `sec_app_inq_last_6mths`, `sec_app_mort_acc`, `sec_app_open_acc`, `sec_app_revol_util`, `sec_app_open_act_il`, `sec_app_num_rev_accts`, `sec_app_chargeoff_within_12_mths`, `sec_app_collections_12_mths_ex_med`, `sec_app_mths_since_last_major_derog`, `hardship_flag`, `hardship_type`, `hardship_reason`, `hardship_status`, `deferral_term`, `hardship_amount`, `hardship_start_date`, `hardship_end_date`, `payment_plan_start_date`, `hardship_length`, `hardship_dpd`, `hardship_loan_status`, `orig_projected_additional_accrued_interest`, `hardship_payoff_balance_amount`, `hardship_last_payment_amount`, `disbursement_method`, `debt_settlement_flag`, `debt_settlement_flag_date`, `settlement_status`, `settlement_date`, `settlement_amount`, `settlement_percentage`, `settlement_term`.

## 5. Cross-Tool Validation Summary

| Metric | Python (`pandas`) | SQL (`loans` table) | Power BI (`banking_loan_dashboard.pbix`) |
|---|---:|---:|---:|
| Total records | `30,000` | `30,000` | `30,000` |
| Total requested (`loan_amnt`) | `$451,592,875.00` | `$451,592,875.00` | `$452M` (rounded card) |
| Total funded (`funded_amnt`) | `$451,422,400.00` | `$451,422,400.00` | `$451M` (rounded card) |
| Avg loan amount | `$15,053.10` | `$15,053.10` | `$15,053` |
| Avg interest rate | `13.1099%` | `13.1099%` | `13.11%` |
| Charged-off rate (resolved) | `20.2272%` | `20.2272%` | `20.23%` |
| Fully Paid / Charged Off / Current / Late | `14,186 / 3,597 / 11,736 / 351` | `14,186 / 3,597 / 11,736 / 351` | `14,186 / 3,597 / 11,736 / 351` |
