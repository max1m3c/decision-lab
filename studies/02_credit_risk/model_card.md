# Model card: mortgage default probability over 24 months (logistic regression B)

[Study](README.md) · [Memo](memo.md) · [Glossary](../../GLOSSARY.md)

A model card is the identity sheet of a model. Banks write one for every model so that a reviewer who did not build it can see what it is for, what it was trained on, how well it works, where it fails and how it will be monitored. Regulators expect this kind of documentation (see the last section).

## What the model does, in plain words

It gives each US mortgage a probability of default within two years of its first payment. It is meant to rank loans by risk, measure a portfolio's expected default rate and run stress scenarios. It is not meant to approve or decline a borrower: it uses how house prices actually moved after the loan was made, which a lender cannot know on the day it lends.

## Identity sheet

| Item | Content |
|---|---|
| Developer | Maxime Cambione. No independent review yet. |
| Type | Logistic regression (Python, statsmodels), 14 variables, some grouped into bands where their effect is not a straight line. Chosen over two gradient boosting challengers. |
| Training data | Freddie Mac sample loans made in 2007 and 2012, without HARP refinancings: 81,516 loans, 3,156 defaults. |
| What it predicts | Default within 24 months: 90 days or more late, home repossessed, or loan ended with a loss (Freddie Mac zero-balance codes 02, 03, 09, 15). Same 90-day threshold as EU bank regulation (CRR article 178). |
| Variables | Credit score, down payment (LTV), debt-to-income ratio (missing values kept as their own group), rate gap to same-quarter market rate, occupancy, purpose, first-time buyer, number of borrowers, property type, channel, term, number of units, change in the state's house prices over the two years, loan-to-value at current prices. |
| Ranking quality (AUC) | 0.89 on training years, 0.80 on 2017 loans, 0.81 on 2024 loans. |
| Level accuracy | Predicted divided by actual default rate: 1.13 on 2017, 0.92 on 2024 before adjustment. |
| Adjustment to recent data | Overall level shifted (+0.088 on the log-odds scale) so that the average prediction matches the 2024 observed rate of 1.71%. The exact 95% confidence interval of that rate (1.54% to 1.89%) is reported as an uncertainty range. |
| Known weaknesses | No unemployment or income variable, so stressed figures are a floor. House prices measured by state only. Training data dominated by the 2007 crisis. Standard fixed-rate loans only. Payment pauses (forbearance) not modelled. |
| Fairness | The data contain no protected characteristic (such as ethnicity). Compared with this model, gradient boosting would give relatively lower risk to borrowers with credit scores of 660 to 739 and small down payments, and relatively higher risk to the safest borrowers (`results/winners_losers_2017.csv`). Any model change should be reviewed with this in mind. |
| Monitoring | Every quarter: ranking quality on newly observed defaults (alert below 0.75); predicted vs actual default rate for each tenth of the portfolio (alert outside 0.8 to 1.25); drift in the distribution of credit scores, down payments and debt ratios. |
| Next review | Before any use beyond this study, and at least once a year. |

## Rules this documentation follows

- Model risk management: the US supervisory guidance SR 11-7 (Federal Reserve and OCC, 2011) expects careful development, independent validation and governance. Here: tests on two later years, challenger models and documented limits; an independent validation is still missing.
- Definition of default: EU CRR article 178 and EBA guidelines EBA/GL/2016/07.
- Calibration of default probabilities: EBA guidelines EBA/GL/2017/16 (representative data and a margin of prudence).
- EU AI Act: AI systems used to assess the creditworthiness of individuals are classified as high risk (Annex III). This model is used for portfolio analysis, not for decisions on individual borrowers; used for such decisions in the EU, it would fall under the high-risk requirements (documentation, human oversight, data quality).

## Use of AI

Code and documentation were drafted with Claude. The checks run and the errors found are listed in [ai_log.md](ai_log.md).
