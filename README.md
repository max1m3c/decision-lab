# Decision Lab

English | [Français](README.fr.md)

I'm Maxime Cambione, a master's student in business and data analytics (applied economics and econometrics) at Université Grenoble Alpes, on a work-study contract at the French national health insurance fund in Isère. This repository collects short studies built the way a bank or a consulting firm would use them. Each one starts from a vague question a manager might ask, answers it with public data and standard econometric tools, and ends with a one-page decision memo that also says what the analysis cannot conclude.

New to the vocabulary? Every technical term is explained in the [glossary](GLOSSARY.md).

## The studies in one minute

| Study | Question | Answer | Read |
|---|---|---|---|
| 02 | US mortgages made in 2024: how many will default, and how many in a severe recession? | 1.7% within two years in the central case, at least 8.3% if house prices fall 30% | [Memo](studies/02_credit_risk/memo.md) |
| 01 | Did the stock market reprice whole industries when ChatGPT came out? | No. Industry prices did not move more than chance would produce; the effect showed up company by company | [Memo](studies/01_genai_repricing/memo.md) |
| 03 | Which French companies are most at risk of insolvency, and how bad could 2027 get? | The riskiest 10% concentrate half of insolvencies; a severe 2027 scenario adds 25%, most in real estate, hotels and restaurants, manufacturing | [Memo](studies/03_french_firms/memo.md) |

## Study 03: insolvency risk of French companies

**Context.** Insolvencies in France fell sharply during COVID, then rose above their pre-COVID level. A bank lending to small and mid-sized companies wants to know which clients are most likely to fail next.

**What I did.** I linked 6.6 million sets of company accounts (open data from the Ministry of the Economy) to 410,000 insolvency judgments published in the official bulletin (BODACC) and to public macro series (INSEE business climate, Euribor, gas prices, unemployment). As in bank stress tests, the work has two layers: a company score that ranks firms, and a sector model that links the overall level of insolvencies to the economy and turns 2027 scenarios into sector multipliers.

![Insolvencies over 12 months: observed, model and 2027 scenarios](studies/03_french_firms/results/v3_insolvencies_and_scenarios.png)

**What I found.** The company score ranks firms well on years it never saw (AUC 0.84 on 2024): the riskiest 10% concentrate half of the insolvencies that follow. Companies whose latest accounts are more than 18 months old fail about three times as often (2.9% against 0.8%). The sector model accounts for most of the rise since 2022: estimated up to 2023, it comes within 2% of the observed totals for 2024 and 2025, where a model without macro variables is 25% too low. A business climate 10 points lower raises insolvencies by about 15%. In a severe 2027 scenario (demand as weak as in 2009, rates and energy prices back up), insolvencies would be 25% above the baseline, with real estate, hotels and restaurants, and manufacturing hit hardest.

[Decision memo](studies/03_french_firms/memo.md) · [Full study](studies/03_french_firms/README.md) · [Working paper, with equations](studies/03_french_firms/paper.md) · [Model card](studies/03_french_firms/model_card.md)

## Study 02: mortgage default risk

**Context.** In our data, mortgages made in 2024 carry a median interest rate of 6.6%, higher than in 2007, and their borrowers spend a larger share of income on debt (median 40%, against 36% in 2017). A bank's risk committee wants to know whether to worry, and about which loans.

**What I did.** I used 200,000 real US mortgages published by Freddie Mac (50,000 per year for 2007, 2012, 2017 and 2024), each followed month by month until June 2026. I trained a model on loans from 2007 and 2012, checked it on 2017 loans it had never seen, then applied it to 2024 loans.

![Share of loans in default within 2 years, by year the loan was made](studies/02_credit_risk/results/default_rate_by_vintage.png)

Loans made just before the 2008 crisis defaulted six times more often than loans made in 2012 or 2017. The 2024 loans are already above 2017. The 2024 bar covers loans made between January and August 2024, the only ones observed for a full two years.

**What the model finds.** Risk depends mostly on two things: the borrower's credit score and the size of the down payment. A borrower with a fair credit score who put down less than 5% is about 90 times more likely to default than one with an excellent score who put down 40% or more.

![Projected chance of default within 2 years for 2024 loans, by credit score and down payment](studies/02_credit_risk/results/pd_heatmap_2024.png)

**Under stress.** If house prices fell by 30%, as in the US Federal Reserve's 2026 stress scenario, two thirds of 2024 borrowers would owe more than their home is worth, and the default rate would rise to at least 8.3%. "At least", because the model does not capture the job losses that come with a recession.

**What else I learned.** A popular machine-learning method (gradient boosting) did no better than a simple logistic regression on years it had not seen, and it underestimated defaults by half. I kept the regression.

[Decision memo](studies/02_credit_risk/memo.md) · [Full study](studies/02_credit_risk/README.md) · [Working paper, with equations](studies/02_credit_risk/paper.md) · [Model card](studies/02_credit_risk/model_card.md)

## Study 01: did markets price generative AI by industry?

**Context.** When ChatGPT came out in November 2022, many investors asked which sectors would win or lose. If the market had repriced whole sectors, an asset manager could play the theme by over- or under-weighting industries.

**What I did.** I measured how 49 US industries moved after three events (ChatGPT's release, GPT-4's release, Nvidia's May 2023 results), compared with what a standard model of stock returns expected. Then I compared these moves with the same calculation on 200 random dates when nothing special happened.

![Abnormal returns of an AI tech basket around three events, with 95% confidence intervals](studies/01_genai_repricing/results/tech_basket_ci.png)

**What I found.** A basket of tech industries (chips, software, hardware, IT services) shows no abnormal move: every confidence interval in the chart crosses zero. Out of 49 industries, the number of "significant" moves is what chance alone would produce. A published study that measures AI exposure company by company does find a strong effect, so the market priced AI inside industries rather than across them.

[Decision memo](studies/01_genai_repricing/memo.md) · [Full study](studies/01_genai_repricing/README.md) · [Working paper, with equations](studies/01_genai_repricing/paper.md)

## How I work

Each study follows the same eight steps, described in [FRAMEWORK.md](FRAMEWORK.md): restate the decision behind the question, choose the indicators, decide whether the question is descriptive, predictive or causal, check what makes the comparison valid, audit the data, estimate, stress-test the result, and write it up with its limits.

I use AI tools (Claude) to write code and documentation faster. Each study has an `ai_log.md` listing what the AI produced, how I checked it, and the errors I found. In study 02, a first version overstated the 2024 default rate (2.7% instead of 1.7%) because of how unfinished loans were counted.

## What the repository contains

```
decision-lab/
├── README.md, README.fr.md      this page, in English and French
├── GLOSSARY.md, GLOSSAIRE.md    plain-language definitions
├── FRAMEWORK.md                 the 8-step method
├── templates/                   memo and model card templates
└── studies/
    ├── 01_genai_repricing/      memo, README, code (src/), results (results/)
    ├── 02_credit_risk/          memo, model card, README, code, results
    └── 03_french_firms/         memo, README, code, results
```

Start with a memo (one page), then the study README for the method, then the code.

## Skills shown here

| Area | Where to see it |
|---|---|
| Econometrics and causal inference | Event study, factor models, placebo tests, multiple-testing control (study 01) |
| Credit risk modelling | Mortgage and company default models, validation on later years, recalibration, challenger models, stress tests, macro satellite model with scenarios (studies 02 and 03) |
| Data engineering on open data | 6.6 million company accounts linked to 1.45 million official notices parsed from raw archives (study 03) |
| Turning a vague question into a decision | The memos: recommendation first, confidence level, what would change my mind |
| Model governance | Model cards, AI logs, published specification search, limits stated in every study |
| Reproducible code | Python pipelines run with `uv`, tested on simulated data with a known answer |

Tools: Python (pandas, statsmodels, scikit-learn), R, SQL, Excel/VBA, Power BI, Git.

## Reproduce

```bash
uv sync
uv run python studies/01_genai_repricing/src/run.py              # downloads public data, writes results/
uv run python studies/01_genai_repricing/src/run.py --synthetic  # offline check on simulated data
# Study 02 needs Freddie Mac sample files (free registration) and the FHFA HPI master file, see its README
uv run python studies/02_credit_risk/src/load.py
uv run python studies/02_credit_risk/src/model.py
uv run python studies/02_credit_risk/src/challenger.py
uv run python studies/02_credit_risk/src/project.py
uv run python studies/02_credit_risk/src/context_charts.py
# Study 03: open data only, see its README for the full sequence
```
