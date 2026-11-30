# Decision memo: which French companies are most at risk of insolvency?

To: SME lending committee · From: Maxime Cambione · November 2026
English | [Français](memo.fr.md) · [Full study](README.md) · [Glossary](../../GLOSSARY.md)

## Recommendation

Put the riskiest tenth of client companies, as ranked by the model, on a watch list: they concentrate more than half of the insolvencies to come. Pay particular attention to hotels and restaurants, construction, manufacturing and transport, and to companies aged 2 to 10 years. Plan for an insolvency rate that is still rising: it was 0.82% among companies with published 2024 accounts, above its pre-COVID level of 0.68%.

## Context

French insolvency proceedings are published in the BODACC, and company accounts are partly available as open data. I linked 6.6 million sets of accounts (2016-2025) to 410,000 opening judgments (2018-2026). A company counts as defaulting if proceedings open between 6 and 18 months after its accounts close, the time a lender would have them in hand. The model learned on 2017 and 2022 accounts, avoiding the COVID years when support measures held failures down, and was tested on 2023 and 2024 accounts.

## What the numbers say

| | 2024 accounts (observed) | 2025 accounts (projection) |
|---|---|---|
| Companies | 659,542 | 401,783 so far |
| Insolvency rate within 6-18 months | 0.82% | 0.72% |
| Share of insolvencies in the riskiest 10% | 54% | 55% (expected) |

Highest projected risk by sector for 2025 accounts: hotels and restaurants 1.2%, education 1.2%, construction 1.1%, manufacturing 1.1%, transport 1.1%. Lowest: energy 0.1%, real estate 0.3%, finance 0.4%.

The warning signs that matter most: low liquidity, a net loss, thin equity (1.4% of companies in the lowest fifth for equity over total assets entered proceedings, against 0.3% in the highest fifth) and high debt relative to equity.

## How sure I am

Fairly sure about the ranking: on 2023 and 2024 accounts the model, never trained on them, puts a company that failed above one that did not 84% to 85% of the time (AUC). Less sure about levels: the model trained on 2017 and 2022 predicted a quarter fewer insolvencies than happened in 2024, because the rate kept rising. After adjusting its level on 2023 outcomes, the gap on 2024 was 6%.

## What I checked along the way

- The BODACC counts match official figures (about 50,000 failures in 2019 and 31,000 in 2020 according to the French Treasury).
- A scorecard regression ranks slightly less well (AUC 0.82) than gradient boosting (0.84 to 0.85); here, unlike in the mortgage study, the machine-learning model holds up on later years, so I kept it.
- SIRENE fields that are updated after a failure (size band, closed status) are excluded to avoid using information from the future.

## What would change my mind

- Insolvencies in the coming quarters falling outside the model's risk groups.
- A new support scheme or a macroeconomic shock, which would move levels in ways the 2017 and 2022 accounts cannot capture.

## Limits

Only about one in three companies entering proceedings ever published accounts in the open data, so the model applies to companies that publish accounts, not to all French companies. Two 2024 BODACC files could not be read. Sector and legal form are current values. The 2025 projection rests on early filers and will move.

## Next step

Add the time since the last filed accounts as a variable: companies that stop filing are a known warning sign, and it would help cover the two thirds of failing companies the current data misses.
