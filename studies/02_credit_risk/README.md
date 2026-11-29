# Study 02 — Which mortgages will default, and can we explain it to a regulator?

## 1. The vague question
> *"Our mortgage book grew fast in 2024 at high rates. Should we be worried, and about which loans?"*
> (typical question from a bank's credit risk committee or a CIB structured-credit desk)

## 2. Restated decision
Which segments of recent mortgage originations deserve tighter monitoring, higher provisions or repricing, and how much would losses move under a housing downturn?
→ Build a probability-of-default (PD) model on past vintages, validate it out of time, then score the 2024 vintage and stress it.

## 3. KPIs
- Primary: **PD at 24 months** (D90 within 24 months of the first payment).
- Model quality: AUC / Gini, calibration (predicted vs observed default rate by decile), stability across vintages.

## 4. Design
| Role | Vintage | Why |
|---|---|---|
| Training | 2007 + 2012 | One crisis vintage, one normal vintage |
| Out-of-time validation | 2017 | Never seen by the model; 24-month window closes before COVID-19 forbearance (2020) |
| Projection | 2024 | Recent loans: score, compare with early delinquencies observed so far, stress test |

**Target:** `default_24m = 1` if, at a loan age ≤ 24 months, the loan is 90+ days delinquent, becomes REO, or terminates with a credit event (zero balance codes 02, 03, 09, 15). Prepayments without a credit event count as non-default.

**Complete window:** a loan enters the default-rate computation only if it *could* have been observed up to month 24 before the performance cutoff. Counting loans that "terminated early" as complete would over-represent early defaults and prepayments in recent vintages (censoring bias).

## 5. Data
Freddie Mac Single-Family Loan-Level Dataset, sample files (simple random sample of 50,000 loans per vintage), File Layout of July 2026, performance data through June 2026.
**Raw and processed loan-level data are not redistributed in this repository** (Freddie Mac terms); only aggregated results are published. To reproduce, register on Freddie Mac Clarity and place the sample files in `data/raw/freddie/sample_YYYY/`.

Known data points:
- 2012: 35% of loans are HARP refinancings (underwater borrowers refinanced under a government program; DTI not disclosed) → excluded from training, analysed separately.
- 2024: only loans with a first payment on or before August 2024 have a complete 24-month window (≈ 21,000 loans).

## 6. Outputs
- `results/data_summary.csv` — loans, default and prepayment rates, missing values, medians by vintage
- next: baseline logit scorecard, gradient boosting challenger, model card, 2024 projection and stress test

## Reproduce
```bash
uv run python studies/02_credit_risk/src/load.py        # builds data/processed/loans_YYYY.csv.gz + results/data_summary.csv
```
