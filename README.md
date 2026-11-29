# Decision Lab

**Applied econometrics for business decisions.** Each study starts from a vague executive question, turns it into a testable hypothesis on public data, and ends with a one-page decision memo, including what the analysis *cannot* conclude.

*Maxime Cambione — MSc Business & Data Analytics (applied economics & econometrics), Université Grenoble Alpes. Work-study at CPAM de l'Isère (French national health insurance): process audits, Python/VBA automation, dashboards.*

---

## Latest finding — Did markets price generative AI at the industry level?

![Tech basket abnormal returns around GenAI events](studies/01_genai_repricing/results/tech_basket_ci.png)

Around ChatGPT's release, GPT-4's release and Nvidia's May 2023 results, a pre-specified AI tech basket (semiconductors, software, hardware, IT services) shows **no abnormal repricing** once market, size, value, profitability and investment factors are controlled for. Across 49 US industries, the number of "significant" moves is no larger than chance would produce.
**Implication:** the GenAI theme was priced at the level of a few firms, not sectors; an industry-tilt strategy would not have captured it.

→ [One-page memo](studies/01_genai_repricing/memo.md) · [Method & data](studies/01_genai_repricing/README.md) · [Code](studies/01_genai_repricing/src)

---

## Studies

| # | Executive question | Method | Data (public) | Status |
|---|---|---|---|---|
| 01 | Did markets reprice industries for generative AI? | Event study (Fama-French 5 factors), placebo inference, multiple-testing control | Kenneth French Data Library | ✅ [Memo](studies/01_genai_repricing/memo.md) |
| 02 | Which borrowers will default, and can we explain it to a regulator? | Logit scorecard vs gradient boosting, explainability, model card | Freddie Mac Single-Family Loan-Level Dataset | 🔜 Next |
| 03 | How fast did ECB rate hikes (2022-23) pass through to corporate loan rates? | Panel local projections | ECB Data Portal | Planned |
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
| Turning vague questions into decisions | Decision memos with recommendation, confidence level and "what would change my mind" |
| Model governance | Model card template (model-risk management, EU AI Act), AI usage log |
| Engineering | Reproducible Python pipeline (uv), tested on simulated data with a known effect |

**Stack:** Python (pandas, statsmodels) · R (fixest) · SQL · Excel/VBA · Power BI · Git

## Reproduce

```bash
uv sync
uv run python studies/01_genai_repricing/src/run.py              # downloads public data, writes results/
uv run python studies/01_genai_repricing/src/run.py --synthetic  # offline check on simulated data
```
