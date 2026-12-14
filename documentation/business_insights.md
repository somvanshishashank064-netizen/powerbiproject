# Business Insights & Recommendations

> **Scope & Sample Caveat:** This is a **descriptive** analysis of a reproducible random sample of **30,000 real Lending Club accepted loans** (`2007-08` to `2018-12`) from `accepted_2007_to_2018Q4.csv.gz`. Totals describe this 30,000-loan sample, not the entire Lending Club portfolio. Charge-off rates are computed strictly on resolved loans (`Charged Off ÷ (Charged Off + Fully Paid)`, `n = 17,783`), excluding `12,217` unresolved loans (`11,736` Current, `351` Late, `129` Grace Period, `1` Default).

---

## 1. Key Portfolio Findings (Phase 7)

### Insight 1: Portfolio Scale & Concentration in Mid-Grade Refinancing
- **Finding:** The 30,000-loan sample totals **$451,592,875** requested (**$451,422,400** funded), averaging **$15,053.10** per loan at a **13.11%** mean interest rate. Volume is heavily concentrated in **Grades B and C** (**17,376 loans**, `57.9%` of count; **$255.02M** requested) and in **debt consolidation + credit card** purposes (**23,835 loans**, `79.5%` of count; **$375.39M** requested).
- **Loan Count:** `30,000` total (`8,841` Grade B, `8,535` Grade C; `16,982` debt_consolidation, `6,853` credit_card).
- **Implication:** Portfolio performance is dominated by middle-risk consumer refinancing rather than niche purposes or prime-only borrowers.
- **Caveat:** Totals reflect the 30k sample; concentration in `CA` (`$62.68M`, `n=4,122`), `TX` (`$39.18M`, `n=2,495`), `NY` (`$35.99M`, `n=2,466`), and `FL` (`$30.92M`, `n=2,162`) largely mirrors state population/origination footprint rather than risk differences.

### Insight 2: Monotonic Charge-Off Escalation and Negative Cash Results in Grades E–G
- **Finding:** Resolved charge-off rates rise steadily from **5.91%** in Grade A (`resolved=3,080`, mean rate `7.09%`) to **52.83%** in Grade G (`resolved=106`, mean rate `28.39%`). On resolved loans (`funded_amnt` vs. `total_rec_prncp + total_rec_int + recoveries`), **Grades A–D** produced positive net cash (**+$7.49M** combined, led by Grade B at **+$3.53M**), whereas **Grades E, F, and G** all produced negative net cash (**-$619,705**, **-$245,433**, and **-$315,294** respectively).
- **Loan Count:** `17,783` resolved loans (`A: 3,080`, `B: 5,190`, `C: 5,018`, `D: 2,665`, `E: 1,270`, `F: 454`, `G: 106`).
- **Implication:** Higher coupon rates in Grades E–G (`21.89%`–`28.39%`) did not offset principal losses on finished loans in this sample, even before servicing costs or time value of money.
- **Caveat:** Grade G (`resolved=106`) and Grade F (`resolved=454`) have smaller resolved sample sizes; additionally, post-charge-off recoveries across all grades recovered only **10.40%–12.46%** of unpaid principal (`n=3,597` charged-off loans).

### Insight 3: 60-Month Loans Carry More Than Double the Charge-Off Rate of 36-Month Loans
- **Finding:** Resolved **60-month** loans experienced a **33.86%** charge-off rate (`resolved=4,395`), compared with **15.75%** for **36-month** loans (`resolved=13,388`).
- **Loan Count:** `30,000` total (`21,278` at 36 months; `8,722` at 60 months); `17,783` resolved.
- **Implication:** Longer amortization periods are strongly associated with higher observed loss rates and slower principal paydown.
- **Caveat:** Term is not randomly assigned—larger loan amounts and riskier grades are disproportionately originated on 60-month terms, and recent 60-month originations have had less time to finish (`49.6%` of all 60-month loans remain unresolved vs. `37.1%` of 36-month loans).

### Insight 4: Recent Vintages (2016–2018) Are Heavily Unresolved (Right-Censoring)
- **Finding:** Unresolved loan share rises sharply in recent origination years: **5.48%** in `2014` (`n=3,139`), **11.38%** in `2015` (`n=5,596`), **33.43%** in `2016` (`n=5,720`), **61.50%** in `2017` (`n=5,927`), and **89.14%** in `2018` (`n=6,564`). Consequently, 2018's apparent **18.09%** resolved charge-off rate (`resolved=713`) reflects only early defaults and payoffs, not mature cohort performance.
- **Loan Count:** `30,000` across `2007`–`2018`.
- **Implication:** Comparing raw charge-off rates across origination years without tracking `% unresolved` would severely understate lifetime risk for 2016–2018 cohorts.
- **Caveat:** Early 2007 (`n=5`, `40.00%`) and 2008 (`n=37`, `27.03%`) cohorts have very small sample counts.

### Insight 5: Higher-Risk Purposes (`small_business`), Higher DTI, and Lower Income Bands Show Higher Loss Rates
- **Finding:** Among purposes with at least `100` resolved loans, **`small_business`** has the highest charge-off rate at **34.31%** (`resolved=204`), well above **`debt_consolidation`** (**22.06%**, `resolved=10,305`), **`credit_card`** (**16.27%**, `resolved=3,970`), and **`home_improvement`** (**14.90%**, `resolved=1,114`). Across income bands, charge-off rates decline monotonically from **23.90%** (`<=40K`, `resolved=3,343`) to **15.12%** (`>150K`, `resolved=972`), while across DTI bands they rise from **16.10%** (`DTI < 10`, `resolved=3,298`) to **29.57%** (`DTI 30+`, `resolved=1,782`).
- **Loan Count:** `17,783` resolved loans across segments (`home_ownership` also differs: Rent `resolved=7,033`, Mortgage `resolved=8,857`, Own `resolved=1,888`).
- **Implication:** Borrower repayment capacity (income and DTI) and loan purpose (`small_business` vs. `credit_card`/`home_improvement`) provide clear risk separation alongside risk grade.
- **Caveat:** Income and DTI are self-reported at application (`30` rows have missing `dti`, `44` rows have `dti > 100`, `30` rows have `annual_inc == 0`), and `verification_status` shows higher charge-off rates for `Verified` (**24.44%**, `resolved=5,586`) than `Not Verified` (**14.81%**, `resolved=5,353`) because riskier applications were more frequently selected for verification.

### Insight 6: Near-Term Delinquency Exposure Is Concentrated in Grades C and D
- **Finding:** **480 loans** are currently in **`Late`** (`351`) or **`Grace Period`** (`129`), representing **$5,571,218.53** in outstanding unpaid principal (`funded_amnt - total_rec_prncp`). Over **65%** of that exposure sits in **Grade C** (`$2,357,307`, `n=195`) and **Grade D** (`$1,287,539`, `n=102`).
- **Loan Count:** `480` active delinquent/grace-period loans (`A: 32`, `B: 96`, `C: 195`, `D: 102`, `E: 41`, `F: 12`, `G: 2`).
- **Implication:** Early collections outreach in Grades C and D targets the largest dollar pool of at-risk active principal before roll-forward to charge-off (where historical recoveries averaged only ~10%–12%).
- **Caveat:** Some Grace Period and 16–30 day Late loans cure back to Current; this snapshot measures gross principal at risk, not expected loss.

---

## 2. Business Recommendations

| # | Recommendation | Tied Finding | What to Monitor | Analytical Boundary (No Causal Claim) |
|---|---|---|---|---|
| **1** | **Review pricing, credit limits, and underwriting thresholds for Grades E–G** (or tighten eligibility for 60-month terms in lower grades) | Grades E–G generated negative resolved net cash (**-$1.18M** combined) despite `21.89%`–`28.39%` average rates; 60-month loans charged off at **33.86%** vs. **15.75%** for 36-month. | Cohort-level net cash (`Principal + Interest + Recoveries - Funded`) at 12, 24, and 36 months on book, split by grade × term. | Observed losses reflect historical Lending Club underwriting and macroeconomic conditions, not that term or grade assignment alone causes default. |
| **2** | **Require tighter DTI caps and supplementary cash-flow checks for `small_business` and `DTI 30+` segments** | `small_business` had the highest high-volume charge-off rate (**34.31%**, `resolved=204`); `DTI 30+` charged off at **29.57%** vs. **16.10%** for `DTI < 10`. | Charge-off rate and early-delinquency roll rate by `purpose` × `dti_band`, alongside missing/extreme `dti` flag counts. | High DTI and `small_business` purpose are correlated with higher historical default; verification status differences reflect underwriting selection rather than verification causing loss. |
| **3** | **Prioritize early-stage delinquency intervention on Grade C & D loans in Grace Period / Late (16–30 days)** | **65.4%** (**$3.64M** of **$5.57M**) of Late + Grace Period principal sits in Grades C (`n=195`) and D (`n=102`), whereas post-charge-off recoveries average only **10.4%–12.5%**. | Cure rate (Late/Grace → Current) vs. roll-to-charge-off rate and recovery % by grade. | Operational impact depends on cure-rate lift; historical recovery rates reflect past collections processes. |
| **4** | **Report vintage-adjusted KPIs (`resolved %` and `unresolved %`) alongside charge-off rates in executive reporting** | `2016`–`2018` vintages are `33.4%`–`89.1%` unresolved, making raw charge-off rates appear artificially low (**18.09%** in 2018 vs. **23.44%** in 2017). | Monthly vintage delinquency curves at equal loan age (e.g., 12-month and 24-month cumulative charge-off rates) rather than raw snapshot totals. | Snapshot status alone cannot separate genuinely improving credit quality from immature loan age. |
