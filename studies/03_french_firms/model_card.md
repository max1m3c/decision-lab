# Model card: French company insolvency risk (company score and sector satellite model)

[Study](README.md) · [Memo](memo.md) · [Glossary](../../GLOSSARY.md)

A model card is the identity sheet of a model: what it is for, what it learned from, how well it works, where it fails and how it should be monitored. This study has two models that work together, as in bank stress tests.

## What the models do, in plain words

The **company score** gives each French company that publishes accounts a probability of entering insolvency proceedings within 12 months of a scoring date. It is meant to rank a portfolio and build a watch list. The **sector model** estimates how many companies of each sector will enter proceedings in a month, given the business climate, interest rates, energy prices and unemployment. It sets the overall level of risk and turns macro scenarios into sector multipliers that can be applied to the company scores.

Neither model is meant to decide, on its own, whether to lend to a given company: a credit decision needs the company's own documents and an analyst's judgment.

## Company score

| Item | Content |
|---|---|
| Developer | Maxime Cambione. No independent review yet. |
| Type | Gradient boosting (scikit-learn HistGradientBoosting), chosen over a logistic scorecard that ranked less well (AUC 0.82 against 0.84). |
| Training data | Companies scored on 1 July 2018 and 1 July 2023 (about 1.9 million company-dates). 2019-2022 left out because the COVID support measures held failures down. |
| What it predicts | Opening of safeguard, receivership or liquidation proceedings published in the BODACC within 12 months of the scoring date. |
| Variables | 13 financial ratios from the latest accounts closed at least 6 months before the scoring date, size, sales growth, net-loss and negative-EBITDA flags, simplified or confidential accounts, months since the latest accounts, number of accounts filed in four years, age, sector, legal form. |
| Excluded on purpose | SIRENE size band and active or closed status (current values that can reflect the failure); companies already in proceedings or recorded as ceased at the scoring date. |
| Ranking quality (AUC) | 0.84 on 2024, 0.83 on 2025 (never seen in training). The riskiest 10% hold 50% of the 2024 insolvencies. |
| Level accuracy | Predicted divided by observed: 0.94 on 2025 before adjustment, 1.04 after shifting the level on 2024 outcomes. |
| Adjustment | Log-odds shift of +0.071 fitted on the 2025 outcomes, used for the 2026 projection. |
| Known weaknesses | Covers about one failing company in three (those that publish accounts). Filing dates are not in the open data, so the "months since latest accounts" signal is measured with some error at past dates. Sector and legal form are current values. |

## Sector model

| Item | Content |
|---|---|
| Type | Poisson regression (quasi-likelihood), exposure = active companies, sector and calendar-month effects, standard errors clustered by month. |
| Data | 13 sectors by 106 months, January 2018 to October 2026; estimation from July 2018. Population: companies with published accounts closed 6 to 54 months earlier and not recorded as ceased, the same as the company score. |
| Drivers | INSEE business climate gap (6-month average, lagged 3 months); 3-month Euribor (12-month average, lagged 6 months); EU gas price (12-month average, log, lagged 6 months); 12-month change in unemployment (lagged 3 months). Extra sensitivities: gas for manufacturing and hotels-restaurants, rates for construction and real estate. Drivers switched off from March 2020 to December 2021 (State support period, own level). |
| Out-of-time test | Estimated to December 2023. Error on yearly totals: -2% (2024), +2% (2025), +11% (January to October 2026). Repeating the last 12 months: -11%, -9%, -12%. Average error by sector: 15% to 18%, against 12% to 14% for repetition. |
| Specification search | Six sets of drivers compared on the test years, all published in `results/v3_specifications.csv`. The test is therefore slightly optimistic. |
| Overdispersion | Pearson chi-square / degrees of freedom = 1.8; handled by quasi-likelihood standard errors. |
| Scenarios | Baseline, adverse and severe paths for November 2026 to December 2027, defined in `src/sector_month.py`. Intervals from 300 draws of the estimated coefficients; they exclude scenario uncertainty. |
| Known weaknesses | One rate cycle and one energy shock in the data. No variable for the repayment of State-guaranteed loans or the backlog of failures postponed during COVID, so part of the 2022-2024 catch-up may be attributed to rates and energy; this would explain why the model overestimates 2026. Macro effects are assumed identical across company sizes. The number of companies at risk for 2027 is held at its October 2026 level, which the delay in publishing accounts pushes down a little. |

## Monitoring

- Every month: observed insolvencies by sector against the sector model's central path; alert if the 12-month total is more than 15% away.
- Every quarter: AUC of the company score on newly observed insolvencies (alert below 0.78); predicted against observed rate by tenth of the portfolio (alert outside 0.8 to 1.25); share of companies with accounts older than 18 months.
- Every year: re-estimate both models with the new year of data and update the scenarios.

## Rules this documentation follows

- Model risk management: SR 11-7 (Federal Reserve and OCC, 2011) and the ECB guide to internal models: development, independent validation, governance. Here: tests on later years, challenger models, published specification search, documented limits. An independent validation is still missing.
- Definition of default: EU CRR article 178 counts insolvency proceedings as an unlikeliness-to-pay event, so the target here is a subset of regulatory default.
- Stress testing: the two-layer design (company scores plus a macro satellite model) follows the approach used in EBA and ECB stress tests.
- EU AI Act: creditworthiness assessment of individuals is high risk (Annex III). This model scores companies, not individuals, and is used for portfolio analysis; sole traders are excluded from the company universe.

## Use of AI

Code and documentation were drafted with Claude. The checks run and the errors found are listed in [ai_log.md](ai_log.md).
