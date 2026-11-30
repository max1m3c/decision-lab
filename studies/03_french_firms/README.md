# Study 03: which French companies are at risk of insolvency?

English | [Français](README.fr.md) · [One-page memo](memo.md) · [Glossary](../../GLOSSARY.md)

## In short

Using only public data, I linked 6.6 million sets of annual accounts filed by French companies between 2016 and 2025 to the 410,000 insolvency proceedings published in the official bulletin (BODACC) since 2018. A model trained on 2017 and 2022 accounts and tested on 2023 and 2024 accounts ranks companies well: the riskiest 10% of companies concentrate 54% of the insolvencies that followed. For accounts closed in 2025, it projects an insolvency rate of 0.72% within 6 to 18 months, highest in hotels and restaurants, construction, manufacturing and transport.

## Why this question

Banks that lend to small and mid-sized companies, and consulting firms that advise them, need to know which companies are likely to fail and where risk is rising. In France, insolvency proceedings (safeguard, receivership, liquidation) are published in the BODACC, and the accounts that companies file are partly released as open data. That is enough to build and test a default model without any private data.

## Data

| Source | What it gives | Size used |
|---|---|---|
| Financial ratios from annual accounts (French Ministry of the Economy, from INPI filings) | Debt, liquidity, margins, payment days, per company and closing date | 6.6 million accounts, 1.6 million companies |
| BODACC insolvency notices (DILA bulk archive) | Which company entered proceedings, and when | 1.45 million notices, 410,000 opening judgments |
| SIRENE register (INSEE) | Sector, creation date, legal form | 1.6 million companies |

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

## Limits

- Only about one company in three entering insolvency proceedings has ever published accounts in the open data. Many failing companies are very small, file under confidentiality, or stop filing before they fail. The model covers companies that publish accounts, and its rates are not national insolvency rates.
- Two daily BODACC files from 2024 are in a format that could not be read (2 of about 255 publication days).
- Sector, creation date and legal form are taken from the current SIRENE file, not as of the closing date.
- No regional breakdown: the open SIRENE file of legal units used here has no address.
- The 2025 accounts available so far come mostly from companies that close their books early in the year or file quickly; the projection will move as more 2025 accounts arrive.

## Research and sources behind the choices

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
```
