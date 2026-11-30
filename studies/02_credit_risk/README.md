# Study 02: which mortgages will default, and how many in a severe downturn?

English | [Français](README.fr.md) · [One-page memo](memo.md) · [Working paper](paper.md) · [Model card](model_card.md) · [Glossary](../../GLOSSARY.md)

## In short

Using 200,000 real US mortgages, I built a model that estimates the probability that a loan defaults within two years. Tested on years it never saw, it ranks borrowers well (AUC 0.80). Applied to loans made in 2024, it projects a 1.7% default rate, about 70% more than for 2017 loans, and at least 8.3% if house prices fell by 30%.

## Why this question

Banks must estimate how many of their loans will not be repaid: it sets their provisions, their capital and the rates they charge. Mortgages made in 2024 combine high rates (median 6.6% in our data, above 2007) and borrowers who spend more of their income on debt (median 40% of income, against 36% in 2017). The question a risk committee would ask is: should we worry, about which loans, and how bad could it get?

## Data

Freddie Mac, one of the two large US mortgage agencies, publishes anonymised loan-level data. I used its sample files: 50,000 loans drawn at random for each of 2007, 2012, 2017 and 2024, with the borrower's credit score, down payment, debt-to-income ratio and other details at origination, then every monthly payment until June 2026. I added the house price index of each US state (FHFA).

The loan-level files are not in this repository, because Freddie Mac's terms do not allow redistribution. Only aggregated results are published here. To reproduce, register for free on Freddie Mac Clarity and place the sample files in `data/raw/freddie/sample_YYYY/`.

![Share of loans in default within 2 years, by year the loan was made](results/default_rate_by_vintage.png)

## Approach

**What counts as a default.** A loan defaults if, within 24 months of its first payment, the borrower is 90 days or more behind, the home is repossessed, or the loan ends with a loss. The 90-day threshold is the one used in European bank regulation. A loan that is repaid early without problems counts as no default.

**Which years for what.**

| Role | Loans made in | Why |
|---|---|---|
| Learn | 2007 and 2012 | One crisis year, one calm year, so the model sees both |
| Test | 2017 | Never seen by the model; its two-year window ends before the 2020 COVID payment pauses |
| Apply | 2024 | The recent loans we want to assess |

Two cleaning choices matter. In 2012, 35% of loans were refinancings under a government programme for borrowers whose home was worth less than their loan (HARP); their debt ratio is not reported, so I left them out. In 2024, only loans whose first payment was due by August 2024 have been observed for two full years, so only those count when measuring the 2024 default rate. Counting the others would overweight loans that ended early, which is the error the first version of the code made (see [ai_log.md](ai_log.md)).

**The model.** A logistic regression with 14 variables: credit score, down payment, debt-to-income ratio, how far the loan's rate is above the market rate that quarter, occupancy, loan purpose, first-time buyer, number of borrowers, property type, channel, loan term, number of units, plus two house-price variables: how much prices changed in the loan's state over the two years, and the resulting loan-to-value at current prices.

## Results

### 1. House prices are what make the model work on new years

| Model | Ranking on 2017 loans (AUC) | Predicted vs actual default rate, 2017 |
|---|---|---|
| A: borrower and loan characteristics only | 0.80 | 3.2% vs 1.0%, three times too high |
| B: A plus house-price change | 0.80 | 1.1% vs 1.0% |

Both models rank borrowers equally well. Model A learned mostly from the 2007 crisis, when prices fell 13% on average over two years, so it expects crisis-level defaults everywhere. In 2017, prices rose 12%. Adding house prices fixes the level: each extra point of price growth lowers the odds of default by about 4%.

![Predicted vs actual default rate by risk group, 2017 loans](results/calibration_oot_2017.png)

On the left, model A's predictions (dashed) sit far above what actually happened. On the right, model B's predictions follow reality.

### 2. Machine learning does not do better here

I compared the regression with two gradient boosting models, a popular machine-learning method.

| Model | Ranking on 2017 (AUC) | Predicted / actual, 2017 | Predicted / actual, 2024 |
|---|---|---|---|
| Logistic regression B (kept) | 0.80 | 1.13 | 0.92 |
| Gradient boosting | 0.79 | 0.46 | 0.54 |
| Gradient boosting with sign constraints | 0.80 | 0.39 | 0.47 |

Gradient boosting fits the training years better, ranks the new years no better, and predicts half the defaults that actually happened. It barely uses the house-price variable, which takes few distinct values (one per state and quarter), so it cannot carry the shift from the 2007 crisis to calmer years. It also narrows the gap between risky and safe borrowers: switching to it would under-price the riskiest loans.

### 3. The 2024 loans

I first adjusted the model's overall level so that it matches the default rate already observed on 2024 loans with two full years of history (1.71%, with a 95% confidence interval of 1.54% to 1.89%). European bank guidelines (EBA/GL/2017/16) require probabilities of default to be calibrated on representative data, with a margin of prudence. Then I applied three house-price scenarios to all 50,000 loans of 2024.

| Scenario | Default rate within 2 years | Range | Loans worth less than the debt |
|---|---|---|---|
| Central: actual prices, then +1.6% a year | 1.7% | 1.5% to 1.8% | 0% |
| House prices -10% | 3.6% | 3.2% to 3.9% | 24% |
| Federal Reserve 2026 severe scenario: prices -30% | 8.3% | 7.6% to 9.0% | 67% |

![Projected 2024 default rate by scenario](results/proj_scenarios.png)

The Fed's severe scenario also pushes unemployment to 10%. The model has no unemployment variable, and research shows job and income losses trigger most defaults, so 8.3% is a floor.

Why are 2024 loans riskier than 2017 loans (1.7% against 1.0%)? Scoring the 2024 borrowers with 2017's house-price growth gives 1.3%. About 0.3 point comes from the borrowers themselves (more debt, smaller down payments, plus the recalibration) and 0.4 point from slower price growth (+5% over two years instead of +12%).

Where the risk sits: the riskiest 10% of loans carry 45% of expected defaults, and the riskiest 20% carry 64%. Borrowers with a credit score between 620 and 699 who put down less than 10% reach 7% to 11% at baseline and more than 20% in the severe scenario. First-time buyers (38% of loans) are at 2.2%, against 1.4% for other borrowers. Florida, Louisiana and Texas have the highest projected rates.

![Projected chance of default for 2024 loans, by credit score and down payment](results/pd_heatmap_2024.png)

A check on loans still in progress: among the 29,000 loans of 2024 not yet observed for two years, 360 have already defaulted, and the model had ranked them as risky (AUC 0.81).

## Limits

- Only standard fixed-rate US loans bought by Freddie Mac: not representative of riskier US loans or of European mortgages.
- A two-year horizon, not the life of the loan, and no estimate of the loss when a loan defaults, so no euro or dollar amount of losses.
- House-price scenarios apply the same change to every state.
- No unemployment variable, which is the first improvement to make.

## Research behind the choices

| Choice | Why | Source |
|---|---|---|
| Default = 90 days late | Regulatory definition used by European banks | EU CRR art. 178; EBA/GL/2016/07 |
| Add house prices | Defaults follow a fall in home equity combined with a cash shortfall | Elul et al. (2010); Ganong & Noel (2023) |
| Test on later years, then recalibrate | Default models break when the lending environment changes | Rajan, Seru & Vig (2015); Kiefer & Mayock (2020); EBA/GL/2017/16 |
| Regression first, machine learning as challenger | Benchmarks of credit-scoring methods; machine-learning gains are unevenly shared between borrowers | Lessmann et al. (2015); Fuster et al. (2022) |
| Stress scenario | Supervisory scenario for 2026 | Federal Reserve, 2026 Stress Test Scenarios |

Full references:
- Elul, R., Souleles, N. S., Chomsisengphet, S., Glennon, D. & Hunt, R. (2010). What "Triggers" Mortgage Default? *American Economic Review P&P*, 100(2).
- European Banking Authority (2016). Guidelines on the application of the definition of default (EBA/GL/2016/07); (2017) Guidelines on PD estimation, LGD estimation and the treatment of defaulted exposures (EBA/GL/2017/16).
- Federal Reserve Board (2026). 2026 Stress Test Scenarios.
- Fuster, A., Goldsmith-Pinkham, P., Ramadorai, T. & Walther, A. (2022). Predictably Unequal? The Effects of Machine Learning on Credit Markets. *Journal of Finance*, 77(1), 5-47.
- Ganong, P. & Noel, P. (2023). Why Do Borrowers Default on Mortgages? *Quarterly Journal of Economics*. NBER WP 27585.
- Kiefer, H. & Mayock, T. (2020). Why Do Models That Predict Failure Fail? FDIC CFR Working Paper 2020-05.
- Lessmann, S., Baesens, B., Seow, H.-V. & Thomas, L. C. (2015). Benchmarking state-of-the-art classification algorithms for credit scoring. *European Journal of Operational Research*, 247(1), 124-136.
- Rajan, U., Seru, A. & Vig, V. (2015). The failure of models that predict failure. *Journal of Financial Economics*, 115(2), 237-260.

## Files

| File | Content |
|---|---|
| `src/load.py` | Reads the Freddie Mac files and builds the default indicator |
| `src/model.py` | Models A and B, test on 2017 |
| `src/challenger.py` | Gradient boosting comparison, who gains and who loses |
| `src/project.py` | Recalibration, 2024 scenarios, risk segments |
| `src/context_charts.py` | The two plain-language charts |
| `results/` | All tables (CSV) and charts (PNG) |
| `memo.md`, `model_card.md`, `ai_log.md` | Decision memo, model documentation, AI log |

## Reproduce

```bash
uv run python studies/02_credit_risk/src/load.py            # needs data/raw/freddie/sample_YYYY/
uv run python studies/02_credit_risk/src/model.py           # needs data/raw/fhfa/hpi_master.csv (FHFA Master HPI, CSV)
uv run python studies/02_credit_risk/src/challenger.py
uv run python studies/02_credit_risk/src/project.py
uv run python studies/02_credit_risk/src/context_charts.py
```
