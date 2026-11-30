# Decision memo: which French companies are most at risk of insolvency, and how bad could 2027 get?

To: SME lending committee · From: Maxime Cambione · November 2026
English | [Français](memo.fr.md) · [Full study](README.md) · [Model card](model_card.md) · [Glossary](../../GLOSSARY.md)

## Recommendation

1. Put the riskiest tenth of client companies, as ranked by the model, on a watch list: they concentrate half of the insolvencies to come. Add any client whose latest accounts are more than 18 months old, whatever its score.
2. Budget for about as many insolvencies in 2027 as in 2026, not for a return to pre-COVID levels: the rate is about 40% above 2018-2019 and the model's central scenario keeps it there.
3. Hold provisions or capital for an adverse case about 12% above the central scenario, and check that the bank could absorb a severe case about 27% above it. Real estate, hotels and restaurants, and manufacturing are the most exposed to such a shock.

## Context

French insolvency proceedings are published in the BODACC, and company accounts are partly available as open data. I linked 6.6 million sets of accounts (2016-2025) to 410,000 opening judgments (2018-2026), and the insolvency counts to seven public macro-financial series. The work has two layers, as in bank stress tests: a company-level model that ranks firms, and a sector-level model that links the overall level of insolvencies to the economy.

## What the numbers say

| | Value | Source |
|---|---|---|
| Insolvency rate over 12 months, companies with recent published accounts, 2018-2019 | 1.0% | observed |
| Same, 2024 and 2025 | 1.4% | observed |
| Share of 2024 insolvencies among the riskiest 10% of companies | 50% | company model, test year |
| Insolvency rate when the latest accounts are more than 18 months old | 2.9%, against 0.8% to 1.0% | observed, 2024 |
| Insolvencies in 2027, central scenario (rate about 1.4%) | 12,500 (12,200 to 12,900) | sector model |
| Adverse scenario (business climate 88, Euribor +1.5 points, gas x2, unemployment +1 point) | 14,000, +12% | sector model |
| Severe scenario (business climate 78 as in 2009, Euribor +2.5 points, gas x3, unemployment +2 points) | 15,900, +27% | sector model |

Counts cover companies with recent published accounts, about one in five of the companies entering proceedings (14,000 of 68,000 in 2024).

What moves the overall level, other things equal: a business climate 10 points lower adds about 15% to insolvencies, one more point of unemployment about 7%, one more point of 3-month Euribor about 4% (12% in real estate), and gas prices 50% higher about 2% (5% in hotels and restaurants).

## How sure I am

Fairly sure about the ranking of companies: on 2024 and 2025, years the model never saw, it puts a company that failed above one that did not 83% to 84% of the time (AUC). Reasonably sure about the direction of the macro effects, which match the research literature and hold across specifications. Less sure about their size: they rest on one rate cycle and one energy shock, with COVID in between. Tested on 2024 to 2026, the sector model was within 2% of the total in 2024 and 2025 and 11% too high in 2026, against 9% to 12% too low when simply repeating the last 12 months and about 25% too low without macro variables. It is better at the total than at the split between sectors.

## What I checked along the way

- BODACC counts match official figures (about 50,000 failures in 2019 and 31,000 in 2020 according to the French Treasury).
- Six combinations of macro drivers were compared on the test years and all are published; three had a driver with the wrong sign or no clear effect and were dropped.
- The sector counts use the same population every month (companies with accounts closed 6 to 54 months earlier). A first version that used every company ever seen in the accounts file overstated the rise since 2018, because recent failures had more time to appear in the file.
- No variable uses information from after the scoring date: SIRENE fields updated after a failure are excluded, and macro drivers are lagged three to six months.
- During the State support period (March 2020 to December 2021) the macro link is switched off, so COVID does not distort the effects.

## What would change my mind

- Insolvencies in the coming quarters falling outside the model's risk groups.
- A shock of a different kind, such as a banking crisis, or a new support scheme: the sector model has never seen one.
- Insolvencies falling clearly below the central scenario, as in 2026: it would mean the post-COVID catch-up is over and the macro effects estimated on 2022-2025 overstate today's risk.

## Limits

The company-level model covers companies that publish accounts, not all French companies, and the accounts file does not say when accounts were filed. Sector and legal form are current values. The scenarios are illustrative: they are not the ECB's or the Banque de France's official scenarios, and their intervals only cover the uncertainty on the estimated effects.

## Next step

Run the same scenarios on the bank's own portfolio: apply the sector multipliers from the sector model to each client's score, and compare the result with current provisions.
