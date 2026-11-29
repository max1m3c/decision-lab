# Decision Lab

🇬🇧 English · 🇫🇷 [Français](README.fr.md)

**Applied econometrics for business decisions.** Each study starts from a vague executive question, turns it into a testable hypothesis on public data, and ends with a one-page decision memo, including what the analysis *cannot* conclude.

*Maxime Cambione — MSc Business & Data Analytics (applied economics & econometrics), Université Grenoble Alpes. Work-study at CPAM de l'Isère (French national health insurance): process audits, Python/VBA automation, dashboards.*

---

## Findings

### 02 — Mortgages originated in 2024: how much risk, and under stress?
![Projected default rate by scenario](studies/02_credit_risk/results/proj_scenarios.png)

A logit model trained on 2007 and 2012 Freddie Mac loans, validated on 2017 and recalibrated on 2024, projects a 24-month default rate of **1.7%** for the 2024 vintage (70% above 2017), rising to **at least 8.3%** under the Federal Reserve's 2026 severely adverse scenario (house prices −30%). The riskiest 20% of loans carry 64% of expected defaults. A gradient-boosting challenger ranks borrowers no better out of time and underestimates default rates by half.
→ [Memo](studies/02_credit_risk/memo.md) · [Model card](studies/02_credit_risk/model_card.md) · [Method & results](studies/02_credit_risk/README.md)

### 01 — Did markets price generative AI at the industry level?
![Tech basket abnormal returns around GenAI events](studies/01_genai_repricing/results/tech_basket_ci.png)

Around ChatGPT's release, GPT-4's release and Nvidia's May 2023 results, a pre-specified AI tech basket shows **no abnormal repricing** once standard risk factors are controlled for, and the number of "significant" industries is no larger than chance. Firm-level studies do find repricing: the theme was priced within industries, not across them.
→ [Memo](studies/01_genai_repricing/memo.md) · [Method & data](studies/01_genai_repricing/README.md)

---

## Studies

| # | Executive question | Method | Data (public) | Status |
|---|---|---|---|---|
| 01 | Did markets reprice industries for generative AI? | Event study (Fama-French 5 factors), placebo inference, multiple-testing control | Kenneth French Data Library | ✅ [Memo](studies/01_genai_repricing/memo.md) |
| 02 | Which mortgages will default, and how many in a severe downturn? | Logit vs gradient boosting, out-of-time validation, recalibration, Fed stress scenario, model card | Freddie Mac Single-Family Loan-Level Dataset, FHFA HPI | ✅ [Memo](studies/02_credit_risk/memo.md) |
| 03 | Which French companies are at risk of insolvency? | Default prediction from financial statements, out-of-time validation | INPI annual accounts, BODACC insolvency notices, INSEE SIRENE, Banque de France | 🔜 Next |
| — | Does AI adoption speed up pharma R&D? (MSc thesis) | Difference-in-differences | PatentsView (USPTO) | Thesis done, memo to come |

## How I work

Every study follows the same 8-step method → [FRAMEWORK.md](FRAMEWORK.md)

1. Restate the **decision** behind the question
2. Build the **KPI tree**
3. Classify the question: descriptive, predictive, **causal** or prescriptive
4. Make the **identification** assumptions explicit, and test them
5. **Audit** the data
6. **Estimate**, reporting effects in business units
7. Stress-test: **placebo**, alternative specifications, power
8. **Govern & communicate**: model card, AI log, one-page memo

**On AI tools:** I use LLMs to go faster (code drafts, documentation). Every AI contribution is logged with how it was verified and what was wrong. See [ai_log.md](studies/01_genai_repricing/ai_log.md).

## Skills demonstrated

| Area | Evidence in this repo |
|---|---|
| Causal inference & econometrics | Event study, factor models, placebo tests, multiple-testing control, minimum detectable effect |
| Credit risk modelling | PD scorecard, out-of-time validation, calibration, challenger models, stress testing with a supervisory scenario |
| Turning vague questions into decisions | Decision memos with recommendation, confidence level and "what would change my mind" |
| Model governance | Model card template (model-risk management, EU AI Act), AI usage log |
| Engineering | Reproducible Python pipeline (uv), tested on simulated data with a known effect |

**Stack:** Python (pandas, statsmodels, scikit-learn) · R (fixest) · SQL · Excel/VBA · Power BI · Git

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
```
