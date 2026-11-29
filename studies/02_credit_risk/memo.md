# Decision memo: US mortgages made in 2024, how much risk and where?

To: credit risk committee · From: Maxime Cambione · November 2026
English | [Français](memo.fr.md) · [Full study](README.md) · [Model card](model_card.md) · [Glossary](../../GLOSSARY.md)

## Recommendation

Monitor more closely, and review the pricing of, the riskiest fifth of 2024 mortgages, and plan capital for a default rate of at least 8% in a severe downturn. These loans are expected to default about 70% more often than 2017 loans (1.7% against 1.0% within two years), and the risk is concentrated: the riskiest 20% of loans carry 64% of expected defaults.

## Context

2024 mortgages were taken out at high rates (median 6.6% in the data) by borrowers who already spend a large share of their income on debt (median 40%). I used 200,000 real US mortgages published by Freddie Mac, from 2007, 2012, 2017 and 2024, each followed month by month until June 2026. A loan counts as defaulted if, within two years, the borrower is 90 days or more behind on payments, the home is repossessed, or the loan ends with a loss. The model learned on 2007 and 2012 loans, was tested on 2017 loans it had never seen, and was then applied to 2024 loans.

## What the numbers say

| Scenario for 2024 loans | Expected default rate within 2 years | Range | Borrowers owing more than their home is worth |
|---|---|---|---|
| Central: actual prices, then +1.6% a year | 1.7% | 1.5% to 1.8% | 0% |
| House prices fall 10% | 3.6% | 3.2% to 3.9% | 24% |
| Federal Reserve 2026 severe scenario: prices fall 30% | 8.3% | 7.6% to 9.0% | 67% |

Who is most at risk: borrowers with a credit score between 620 and 699 who put down less than 10% (7% to 11% at baseline, more than 20% in the severe scenario) and first-time buyers (2.2% against 1.4% for other borrowers). Florida, Louisiana and Texas have the highest rates.

Why 2024 is riskier than 2017: about 0.3 point comes from the borrowers (more debt, smaller down payments) and 0.4 point from slower house-price growth (+5% over two years instead of +12%).

## How sure I am

Fairly sure about who is risky: on 2017 loans, the model puts actual defaulters above non-defaulters 80% of the time (AUC 0.80), and 81% of the time on the 2024 defaults already observed. Less sure about the exact levels, which depend on house prices and on an adjustment to recent data. The severe-scenario figure leaves out job losses, so it is a floor.

## What I checked along the way

- Without house prices, the model is three times too pessimistic: it predicts 3.2% for 2017 against 1.0% observed, because it learned mostly from the 2008 crisis. With house prices, it predicts 1.1%.
- A machine-learning challenger (gradient boosting) ranks borrowers no better on new years, predicts half of the defaults that actually happened, and gives the riskiest borrowers relatively lower risk scores. I kept the simpler regression.

## Research and rules behind the choices

Rajan, Seru and Vig (2015) and Kiefer and Mayock (2020) show that default models break when lending conditions change, hence the test on later years and the adjustment to recent data. Elul et al. (2010) and Ganong and Noel (2023) show that falling home equity and income shocks trigger defaults, hence house prices in the model and unemployment as the main missing piece. Fuster et al. (2022) show that machine-learning gains are unevenly shared between borrowers, hence the check on who gains and who loses. The 90-day definition and the calibration on recent data follow European bank rules (CRR article 178, EBA guidelines).

## What would change my mind

- 2024 defaults in the coming quarters running well above or below what the model predicts for each risk group.
- A rise in unemployment, which the model does not capture.

## Limits

Only standard fixed-rate loans bought by Freddie Mac, so not representative of riskier US loans or of European mortgages. A two-year horizon, and no estimate of the loss per default, so no amount in dollars. The house-price scenarios apply the same change in every state.

## Next step

Add state unemployment to the model and rerun the Fed scenario with both house prices and jobs, then set up the quarterly check described in the [model card](model_card.md).
