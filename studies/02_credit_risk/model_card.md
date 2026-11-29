# Model card — Mortgage PD, 24 months (Logit B)

| Field | Content |
|---|---|
| Purpose / decision supported | Rank and quantify the probability that a US conforming mortgage is 90+ days delinquent, REO or liquidated with a loss within 24 months of its first payment; support portfolio monitoring, pricing review and stress testing. Not an origination (approve/decline) model, because it uses the realized house-price path after origination. |
| Owner / reviewer | Maxime Cambione (developer). Independent review: not yet performed. |
| Model type | Logistic regression (statsmodels), 14 variables, binned where the effect is non-linear. Champion selected against two gradient-boosting challengers. |
| Training data | Freddie Mac Single-Family Loan-Level Dataset, sample files 2007 and 2012 (50,000 loans each), HARP refinancings excluded; 81,516 loans, 3,156 defaults. |
| Target | `default_24m`: 90+ days past due, REO, or zero-balance codes 02/03/09/15 at loan age ≤ 24 months. Aligned with the 90-days-past-due criterion of EU CRR Art. 178. |
| Features | FICO, LTV, DTI (missing as own category), spread at origination (rate minus same-quarter median), occupancy, purpose, first-time buyer, number of borrowers, property type, channel, term, units; **state house-price change over the 24-month window** (FHFA purchase-only index) and mark-to-market LTV band. |
| Performance | AUC 0.89 in sample; **0.80 out of time (2017)**; 0.81 on 2024. Predicted / observed default rate: 1.13 (2017), 0.92 (2024, before recalibration). |
| Calibration | Intercept shifted by +0.088 log-odds to match the 2024 observed rate (1.71%); uncertainty band from the exact binomial 95% CI (1.54-1.89%). |
| Known limits & failure modes | No unemployment or income-shock variable (stressed PDs are a lower bound); house-price effect is state-level only; 2007-dominated training sample; conforming loans only; behaviour of borrowers under forbearance programs not modelled. |
| Fairness / sensitive variables | No protected attribute in the data. Switching to gradient boosting would lower PDs for FICO 660-739 / high-LTV borrowers and raise them for FICO 780+ relative to the logit (see `results/winners_losers_2017.csv`); to be reviewed before any model change. |
| Monitoring | Quarterly: AUC on newly observed defaults (alert below 0.75); predicted / observed default rate by decile (alert outside 0.8-1.25); population stability of FICO, LTV, DTI distributions. |
| Review date | Before any use beyond this study, and at least annually. |

## Regulatory context
- **Model risk management**: US supervisory guidance SR 11-7 (Federal Reserve / OCC, 2011) expects sound development, independent validation and governance. Here: out-of-time validation on two vintages, challenger models, documented limits; independent validation still missing.
- **Definition of default**: EU CRR Art. 178 and EBA/GL/2016/07 (90 days past due).
- **PD calibration**: EBA/GL/2017/16 (calibration on representative data with a margin of conservatism).
- **EU AI Act**: AI systems used to evaluate the creditworthiness of natural persons are high-risk (Annex III). This logistic model is a statistical model used for portfolio analysis, not for individual credit decisions; if used for decisions on individuals in the EU, the high-risk requirements would apply (documentation, human oversight, data quality).

## AI assistance
Code and documentation drafted with Claude; checks and errors found are logged in [ai_log.md](ai_log.md).
