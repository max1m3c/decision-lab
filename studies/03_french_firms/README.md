# Study 03: which French companies are at risk of insolvency?

English | [Français](README.fr.md) · [One-page memo](memo.md) · [Working paper](paper.md) · [Model card](model_card.md) · [Glossary](../../GLOSSARY.md)

## In short

Using only public data, I linked 6.6 million sets of annual accounts filed by French companies between 2016 and 2025 to the 410,000 insolvency proceedings published in the official bulletin (BODACC) since 2018, then to seven public macro-financial series. The study has three layers:

1. **Which companies.** A company-level model ranks firms well on years it never saw (AUC 0.84): the riskiest 10% concentrate half of the insolvencies that follow. Companies that stop filing accounts fail about three times as often.
2. **How many, and why.** A sector-month model links insolvencies to business climate, interest rates, energy prices and unemployment. It accounts for most of the rise since 2022 and, tested on 2024 to 2026, comes within 2% of the observed total in 2024 and 2025 and 11% too high in 2026, against about 25% too low without macro variables.
3. **What if.** In a severe but plausible 2027 scenario (demand as weak as in 2009, rates back up, gas prices tripled), insolvencies would be about 24% above the baseline; real estate, hotels and restaurants, and manufacturing are the most sensitive.

## Why this question

Banks that lend to small and mid-sized companies, and consulting firms that advise them, need to know which companies are likely to fail and where risk is rising. In France, insolvency proceedings (safeguard, receivership, liquidation) are published in the BODACC, and the accounts that companies file are partly released as open data. That is enough to build and test a default model without any private data.

## Data

| Source | What it gives | Size used |
|---|---|---|
| Financial ratios from annual accounts (French Ministry of the Economy, from INPI filings) | Debt, liquidity, margins, payment days, per company and closing date | 6.6 million accounts, 1.6 million companies |
| BODACC insolvency notices (DILA bulk archive) | Which company entered proceedings, and when | 1.45 million notices, 410,000 opening judgments |
| SIRENE register (INSEE) | Sector, creation date, legal form | 1.6 million companies |
| Macro series (INSEE, OECD and IMF via FRED) | Business climate, Euribor, gas price, unemployment, 10-year yields, VIX | Monthly, 2016-2026 |

The BODACC counts match official figures: the French Treasury reports about 50,000 business failures in 2019 and 31,000 in 2020, against 49,494 and 31,208 opening judgments in the files used here.

None of the company-level files are in this repository. Only aggregated results are published, and no list of named companies.

![Share of companies entering insolvency proceedings after their accounts, by closing year](results/default_rate_by_cohort.png)

The chart shows why the choice of years matters. Accounts closed in 2019 and 2020 were followed by very few insolvencies: COVID support measures (state-guaranteed loans, deferred charges) held failures down, and the French Treasury estimates that about 40,000 failures were avoided between March 2020 and October 2021. The catch-up that followed lifted the rate above its pre-COVID level from the 2022 accounts onward.

## Approach

**What counts as a default.** A company defaults if an insolvency procedure (safeguard, receivership or liquidation) is opened between 6 and 18 months after the closing date of its accounts. The first 6 months are skipped because accounts are filed and published several months after closing, so a lender could not have used them earlier. Companies already in proceedings in the two previous years are left out.

**Which years for what.**

| Role | Accounts closed in | Insolvencies observed | Why |
|---|---|---|---|
| Learn | 2017 and 2022 | mid-2018 to end-2019; mid-2023 to end-2024 | One year before COVID, one after the support measures ended |
| Test | 2023 | mid-2024 to end-2025 | Never seen by the model |
| Check | 2024 | mid-2025 to mid-2026 | Most recent complete year |
| Project | 2025 | from mid-2026 | The risk ahead |

Accounts closed in 2018 to 2021 are left out of the training years because their outcome windows fall in the COVID period or the catch-up that followed.

**What the model uses.** Thirteen financial ratios (equity over total assets, debt over equity, liquidity, interest coverage, margins, cash flow, repayment capacity, customer and supplier payment days, inventory days, working capital), size, sales growth, a net-loss flag, company age, sector and legal form. Sector, age and legal form come from SIRENE. The SIRENE size band and active or closed status are not used: they are current values and can reflect the insolvency itself.

**Two models.** A logistic regression on ratios cut into five groups each (the scorecard format banks use), and a gradient boosting model on the raw values.

## Results

| Model | Ranking on 2023 accounts (AUC) | Ranking on 2024 accounts (AUC) | Share of insolvencies in the riskiest 10%, 2024 |
|---|---|---|---|
| Logistic regression (scorecard) | 0.82 | 0.82 | 48% |
| Gradient boosting (kept) | 0.85 | 0.84 | 54% |

Unlike in study 02, machine learning does better here. Financial ratios interact (a high debt ratio is more dangerous when liquidity is low), and the model does not have to carry a macroeconomic variable from one period to another. Both models predict about 25% fewer insolvencies than observed in 2024, because the insolvency rate kept rising after 2022. I shifted the model's overall level using 2023 outcomes and checked the result on 2024: the gap falls from 24% to 6%. For the projection, the level is set on the 2024 outcomes.

What matters most to the model (loss of AUC when a variable is shuffled): the liquidity ratio, a net loss, the sector, equity over total assets and debt over equity. In plain numbers, among training companies in the lowest fifth for equity over total assets, 1.4% entered proceedings, against 0.3% in the highest fifth.

**Projection for accounts closed in 2025** (402,000 companies so far): an average risk of 0.72% within 6 to 18 months, about 2,900 expected insolvencies among these companies. The riskiest 10% carry 55% of the expected insolvencies.

![Projected insolvency risk by sector, accounts closed in 2025](results/projected_pd_by_sector.png)

Companies aged 2 to 10 years are the most exposed (0.8% to 0.9%), companies over 20 years the least (0.6%).

## Version 2: scoring every company, including those that stopped filing

Version 1 followed each set of accounts, so a company that stopped filing before it failed was invisible. Version 2 scores every company on a fixed date, as a bank reviews its portfolio: its latest available accounts, how long ago they closed, and how many accounts it filed in the last four years. Companies already in proceedings or recorded as ceased are left out. Scoring dates are 1 July of each year from 2018 to 2025; the model learns on 2018 and 2023, is tested on 2024 and checked on 2025.

This covers about 14,000 insolvencies a year, against about 5,500 in version 1.

![Insolvency rate by months since the latest accounts](results/v2_default_rate_by_filing_delay.png)

A company whose latest accounts are more than 18 months old is about three times as likely to enter proceedings in the next year (2.9% against 0.8% to 1.0%). The months since the latest accounts become the strongest variable in the model.

| Model (gradient boosting) | AUC, 2024 | AUC, 2025 | Share of insolvencies in the riskiest 10%, 2024 | Predicted / observed, 2025 |
|---|---|---|---|---|
| Accounts only | 0.82 | 0.81 | 45% | 0.81 |
| Plus filing signals (kept) | 0.84 | 0.83 | 50% | 0.94 |
| Plus sector insolvency trend | 0.84 | 0.83 | 50% | 0.98 |

The sector insolvency trend (openings in the sector over the previous six months, from the BODACC) does not improve the ranking but brings the predicted level closer to reality. Jacobson, Lindé and Roszbach (2013) report the same pattern on Swedish firms: firm-level data rank companies, macroeconomic factors are needed for the overall level of risk.

Projection from 1 January 2026, recalibrated on 2025 outcomes: 949,000 companies, average risk 1.5% over 2026, about 14,000 expected insolvencies; the riskiest 10% carry 51% of them. Among the 10,107 companies with sales of EUR 50 million or more, 0.5% had entered proceedings by late November 2026; among the 200 the model ranked riskiest, 6% had, about twelve times more. The list of named companies is kept off this repository.

## Version 3: macro drivers and 2027 scenarios

The company-level model ranks firms, but it learns on two dates, so it cannot tell how the overall level of risk moves with the economy. Bank stress tests solve this with a separate "satellite" model that links default rates to macro variables; Jacobson, Lindé and Roszbach (2013) show why both layers are needed. I built one on monthly data.

**Unit and data.** 13 sectors by 106 months (January 2018 to October 2026): the number of companies that entered insolvency proceedings, divided by the number of companies at risk. Both count only companies with published accounts closed 6 to 54 months earlier, the same population as the company score; this keeps the population comparable over time, since a company that failed in 2018 had less time to appear in an accounts file that starts in 2016. The macro series are public and monthly: INSEE business climate, 3-month Euribor, EU natural gas price, French unemployment, plus three candidates that were tested and not kept (France-Germany 10-year spread, VIX market stress, changes instead of levels). `src/macro_download.py` fetches them from FRED and INSEE.

**Model.** A Poisson regression with sector and calendar-month effects (courts slow down in August) and drivers lagged three to six months, so that only information available at the time is used. From March 2020 to December 2021 the State support measures broke the usual link between the economy and failures, so this period gets its own level and the macro drivers are switched off during it. Standard errors are clustered by month, because all sectors share the same macro values in a given month.

**Tested on years it never saw.** Estimated on July 2018 to December 2023, tested on January 2024 to October 2026:

| Model | Error on total, 2024 | 2025 | 2026 (Jan-Oct) |
|---|---|---|---|
| Sector, season and support period only | -25% | -24% | -26% |
| Same rate as the last 12 months | -11% | -9% | -12% |
| With macro drivers (kept) | -2% | +2% | +11% |

![Insolvencies over 12 months: observed, model and 2027 scenarios](results/v3_insolvencies_and_scenarios.png)

Without macro variables the model expects insolvencies to stay at their late-2022 level. With them, it follows the rise and the 2024-2025 plateau. In 2026 it expects a further rise that did not happen: unemployment went up and gas prices jumped in March 2026, but insolvencies eased. Sector by sector, simply repeating each sector's last 12 months is a little more accurate (12% to 14% average error against 15% to 18%): the macro model is better at the total than at the split between sectors.

I tried six combinations of drivers; all are in `results/v3_specifications.csv`. Three had at least one driver with the wrong sign or no clear effect (for example, more market stress going with fewer insolvencies), and one overshot 2025 by 32%. The kept version has the right sign and a clear effect for every driver and the smallest errors on 2024 and 2025. Picking among six versions on the test years makes the test a little optimistic.

![Effect of an adverse move in each driver](results/v3_macro_effects.png)

| Adverse move, other drivers unchanged | Change in insolvencies | 90% interval |
|---|---|---|
| Business climate 10 points lower (one standard deviation) | +15% | +9% to +23% |
| Unemployment up 1 point over a year | +7% | +1% to +12% |
| 3-month Euribor 1 point higher (12-month average) | +4% | +2% to +5% |
| Gas price 50% higher (12-month average) | +2% | +1% to +3% |

Two sectors react more than the others, as expected: real estate to interest rates (about +12% per point), hotels and restaurants to energy prices (about +5% for gas 50% higher).

**2027 scenarios.** Each series moves from its October 2026 value to its scenario value between November 2026 and April 2027, then stays there.

| Scenario | Assumptions | Insolvencies in 2027 | 90% interval | vs baseline |
|---|---|---|---|---|
| Baseline | Every series stays at its latest value | 12,800 | 12,300 to 13,200 | |
| Adverse | Business climate 88 (2012-2013 low), Euribor +1.5 points, gas price x2, unemployment +1 point | 14,000 | 13,300 to 14,700 | +10% |
| Severe | Business climate 78 (2009), Euribor +2.5 points, gas price x3, unemployment +2 points | 15,900 | 14,600 to 17,300 | +24% |

These counts cover companies with recent published accounts, about one in five of the companies that entered proceedings in 2024 (14,000 of 68,000 in the BODACC). In the baseline, the rate stays around 1.4% a year, as in 2024-2026, against 1.0% in 2018-2019. The intervals reflect only the uncertainty on the estimated effects, not on the scenarios themselves. The baseline rates for 2027 are highest in construction (2.5%), hotels and restaurants (2.2%) and transport (2.1%) (`results/v3_scenarios_2027_by_sector.csv`). The sector multipliers are also applied, privately, to the company-level watch list.

## Limits

- The macro model rests on one rate cycle and one energy shock, with COVID in the middle. Its effects are estimates of how things went in 2018-2026, not laws, and a different kind of shock (a banking crisis, for example) could play out differently.
- The open accounts file does not record when accounts were filed. At past scoring dates, accounts filed late already appear, so the filing-delay signal is measured with some error.
- Only about one company in three entering insolvency proceedings has ever published accounts in the open data. Many failing companies are very small, file under confidentiality, or stop filing before they fail. The model covers companies that publish accounts, and its rates are not national insolvency rates.
- Two daily BODACC files from 2024 are in a format that could not be read (2 of about 255 publication days).
- Sector, creation date and legal form are taken from the current SIRENE file, not as of the closing date.
- No regional breakdown: the open SIRENE file of legal units used here has no address.
- The 2025 accounts available so far come mostly from companies that close their books early in the year or file quickly; the projection will move as more 2025 accounts arrive.

## Research and sources behind the choices

- Jacobson, Lindé and Roszbach (2013, *Journal of the European Economic Association*): firm-level data rank companies, macroeconomic factors set the level of risk.
- Duffie, Saita and Wang (2007, *Journal of Financial Economics*) and Duffie, Eckner, Horel and Saita (2009, *Journal of Finance*): default rates depend on firm data and on common factors such as interest rates; defaults cluster in time more than firm data alone explain.
- Carling, Jacobson, Lindé and Roszbach (2007, *Journal of Banking & Finance*) and Bonfim (2009, *Journal of Banking & Finance*): the business cycle and interest rates add to firm ratios in explaining bank loan defaults.
- Banque de France (2023) on the energy price shock and the rise in lending rates to small firms after 2022, which motivated the energy and rate drivers.
- Altman (1968) and Ohlson (1980) established the use of financial ratios (leverage, liquidity, profitability) to predict corporate failure; the ratios used here belong to the same families.
- The French government's "Signaux faibles" project computes the financial ratios used here from INPI filings, to detect companies in difficulty.
- French Treasury and Banque de France analyses of failures during and after COVID motivate leaving 2018-2021 accounts out of training.
- Testing on later years and recalibrating follow the same logic as study 02 (Rajan, Seru and Vig 2015; EBA/GL/2017/16).

## Files

| File | Content |
|---|---|
| `src/download.py`, `src/bodacc_dila.py` | Download ratios, SIRENE and BODACC |
| `src/parse_bodacc.py` | Reads the BODACC archives into one table |
| `src/prepare.py` | Slim copies of the large files |
| `src/build.py` | One row per company and accounts, with the default indicator |
| `src/model.py` | Models, tests, recalibration, projection, charts |
| `src/build_scoring.py`, `src/model_scoring.py` | Version 2: scoring dates, filing signals, sector trend |
| `src/macro_download.py`, `src/sector_month.py` | Version 3: macro series, sector-month model, 2027 scenarios |
| `src/private_watchlist.py` | Private list of named companies, kept on the local computer |
| `results/` | Aggregated tables and charts only |

## Reproduce

```bash
uv run python studies/03_french_firms/src/download.py ratios
uv run python studies/03_french_firms/src/download.py sirene
uv run python studies/03_french_firms/src/bodacc_dila.py download --years 2018-2026
uv run python studies/03_french_firms/src/parse_bodacc.py
uv run python studies/03_french_firms/src/prepare.py
uv run python studies/03_french_firms/src/build.py
uv run python studies/03_french_firms/src/model.py
uv run python studies/03_french_firms/src/build_scoring.py
uv run python studies/03_french_firms/src/model_scoring.py
uv run python studies/03_french_firms/src/macro_download.py
uv run python studies/03_french_firms/src/sector_month.py
```
