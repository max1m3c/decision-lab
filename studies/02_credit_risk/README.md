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

## 5b. Literature behind the design choices
| Choice | Supported by | Consequence for this study |
|---|---|---|
| Default = 90+ days past due | EU Capital Requirements Regulation, Art. 178 (default when the obligor is more than 90 days past due on a material obligation); EBA Guidelines on the definition of default (EBA/GL/2016/07) | Target `default_24m` uses the 90-day threshold. Fuster et al. (2022) use the same threshold over 3 years; we keep 24 months so that the 2017 window closes before COVID-19 forbearance |
| Origination variables are not enough | Elul et al. (2010): negative equity *and* illiquidity both trigger default, and county unemployment shocks interact with LTV. Ganong & Noel (2023): most defaults follow negative life events, often combined with negative equity | **Add post-origination house-price change (FHFA state HPI)** so the model can capture negative equity, and so the 2024 stress test has a channel for a price shock |
| Out-of-time validation is mandatory | Rajan, Seru & Vig (2015): default models break when the data-generating process changes (Lucas critique); Kiefer & Mayock (2020): predictive performance of mortgage models varies over the credit cycle | Validate on 2017, never on a random split only; present the 2024 projection with explicit uncertainty |
| Logit benchmark + ML challenger | Lessmann et al. (2015): large benchmark of classifiers for credit scoring; Fuster et al. (2022): ML gains are unevenly distributed across borrower groups | Logit scorecard as the explainable baseline; gradient boosting as challenger; report who gains or loses when switching models (by FICO band, state, first-time buyer) |

### References
- Elul, R., Souleles, N. S., Chomsisengphet, S., Glennon, D. & Hunt, R. (2010). What "Triggers" Mortgage Default? *American Economic Review P&P*, 100(2). Federal Reserve Bank of Philadelphia WP 10-13.
- European Banking Authority (2016). Guidelines on the application of the definition of default under Article 178 of Regulation (EU) No 575/2013 (EBA/GL/2016/07).
- Fuster, A., Goldsmith-Pinkham, P., Ramadorai, T. & Walther, A. (2022). Predictably Unequal? The Effects of Machine Learning on Credit Markets. *Journal of Finance*, 77(1), 5-47.
- Ganong, P. & Noel, P. (2023). Why Do Borrowers Default on Mortgages? *Quarterly Journal of Economics*. NBER WP 27585.
- Kiefer, H. & Mayock, T. (2020). Why Do Models That Predict Failure Fail? FDIC CFR Working Paper 2020-05.
- Lessmann, S., Baesens, B., Seow, H.-V. & Thomas, L. C. (2015). Benchmarking state-of-the-art classification algorithms for credit scoring: An update of research. *European Journal of Operational Research*, 247(1), 124-136.
- Rajan, U., Seru, A. & Vig, V. (2015). The failure of models that predict failure: Distance, incentives, and defaults. *Journal of Financial Economics*, 115(2), 237-260.

## 6. Outputs
- `results/data_summary.csv` — loans, default and prepayment rates, missing values, medians by vintage
- `results/model_performance.csv` — AUC, Gini, Brier, predicted vs observed default rate (train, out-of-time 2017, recent 2024)
- `results/calibration_oot_2017.png` / `calibration_deciles.csv` — predicted vs observed default rate by risk decile
- `results/logit_odds_ratios.csv` — odds ratios with 95% CI for both models
- `results/hpa_24m_by_vintage.csv` — state house-price change over the 24-month window, by vintage
- `results/challenger_performance.csv`, `challenger_calibration_2017.png` — logit vs gradient boosting (free and monotone)
- `results/gbm_permutation_importance.csv` — which variables drive the GBM (AUC drop, 2017)
- `results/winners_losers_2017.csv` — who gets a lower/higher PD when switching from logit to GBM
- `results/proj_*.csv`, `proj_scenarios.png` — 2024 projection: recalibration, scenarios, decomposition, segments, states, concentration
- next: model card and one-page decision memo

### 2024 projection and stress test (Logit B, recalibrated)
**Method, grounded in the literature**
1. *Recalibration.* Default models drift when the lending environment changes (Rajan, Seru & Vig 2015; Kiefer & Mayock 2020), and EBA/GL/2017/16 asks for PDs calibrated on representative recent data with a margin of conservatism. The intercept is shifted so that the mean PD matches the observed 24-month default rate of the 2024 loans with a complete window (1.71%, 95% CI 1.54-1.89%); the CI is carried as an uncertainty band.
2. *Baseline.* Realized state house prices up to the last FHFA quarter, then +1.6% a year (FHFA HPI, January 2026).
3. *Stress.* The 2024 book facing a shock during its first 24 months: house prices −10% and −30% (2026 Federal Reserve severely adverse scenario). Training data include declines down to −46%, so the model is not extrapolating.
4. *Lower bound.* The Fed scenario also raises unemployment to 10%. The model has no unemployment channel, and cash-flow shocks drive most defaults (Elul et al. 2010; Ganong & Noel 2023), so stressed PDs are a lower bound.

| Scenario | 24-month PD | 95% band | Loans underwater (mark-to-market LTV > 100%) |
|---|---|---|---|
| Baseline | 1.7% | 1.5-1.8% | 0% |
| House prices −10% | 3.6% (×2.1) | 3.2-3.9% | 24% |
| Fed severely adverse, house prices −30% | **8.3% (×5.0)** | 7.6-9.0% | 67% |

**Why is 2024 riskier than 2017 (1.0%)?** Re-scoring 2024 borrowers in the 2017 house-price environment gives 1.3%: about 0.3 point comes from the borrower mix (higher DTI, more high-LTV loans) and 0.4 point from slower house-price growth (+5% over 24 months instead of +12%).

**Where the risk sits (baseline):** the riskiest 10% of loans carry 45% of expected defaults, the riskiest 20% carry 64%. FICO 620-699 with LTV above 90% reach 7-11% PD at baseline and 20%+ under the Fed scenario; first-time buyers (38% of the book) have a PD of 2.2% vs 1.4% for others. Highest-PD states at baseline: Florida, Louisiana, Texas.

**Early-warning check:** on the 29,000 loans whose window is not complete yet, the model ranks the 360 defaults observed so far with an AUC of 0.81.

### Challenger result: gradient boosting does not beat the logit out of time
| Model | AUC train | AUC 2017 | Predicted / observed, 2017 | Predicted / observed, 2024 |
|---|---|---|---|---|
| Logit B (champion) | 0.89 | **0.80** | **1.13** | **0.92** |
| GBM, unconstrained | 0.91 | 0.79 | 0.46 | 0.54 |
| GBM, monotone constraints | 0.90 | 0.80 | 0.39 | 0.47 |

- The GBM fits the training data better but ranks 2017 borrowers no better, and **underestimates default risk by half** in both later vintages.
- Permutation importance shows the GBM essentially ignores the house-price change (state-level variable, few distinct values): it cannot carry the macro shift from 2007 to later years, which the logit captures with a single coefficient.
- Winners and losers (relative to the average shift): the GBM compresses risk differences. Borrowers with FICO 660-739, LTV above 90% or DTI above 36% get relatively *lower* PDs, while the safest borrowers (FICO 780+, LTV ≤ 60%) get relatively *higher* ones, although observed default rates go the other way. Switching would under-price the riskiest segments.
- **Decision: keep Logit B as champion**; the GBM is kept as a benchmark for ranking power.

### Baseline result (logit, trained on 2007 + 2012 excluding HARP)
| Model | Out-of-time 2017: AUC | Predicted / observed default rate, 2017 | Same, 2024 (complete window) |
|---|---|---|---|
| A — origination variables only | 0.80 | **3.2×** (3.2% vs 1.0%) | 1.9× |
| B — A + state house-price change | 0.80 | **1.1×** (1.1% vs 1.0%) | 0.9× |

Both models *rank* borrowers equally well, but the origination-only model, trained on a sample dominated by the 2007 crisis, overstates default risk threefold in 2017. Adding the realized house-price path (−13% on average for 2007 loans, +12% for 2017 loans) restores calibration: each additional point of house-price growth lowers the odds of default by about 4%. This is the instability documented by Rajan, Seru & Vig (2015) and Kiefer & Mayock (2020), and the reason Model B is used for stress testing.

## Reproduce
```bash
uv run python studies/02_credit_risk/src/load.py        # builds data/processed/loans_YYYY.csv.gz + results/data_summary.csv
uv run python studies/02_credit_risk/src/model.py       # needs data/raw/fhfa/hpi_master.csv (FHFA Master HPI, CSV)
```
