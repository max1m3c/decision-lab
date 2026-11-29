# From a vague question to a decision — my 8-step method

🇬🇧 English · 🇫🇷 [Français](FRAMEWORK.fr.md)

Stakeholders rarely ask well-posed questions. "Is AI a threat for our clients?" or "Why are margins down?" are starting points, not specifications. This is the method I apply to each one.

## 1. Restate the decision
- Who decides, what are the options, and by when?
- One sentence: *"We must choose between A and B; the analysis should tell us which one creates more value, and how confident we are."*
- If no decision depends on the answer, say so: it is monitoring, not analysis.

## 2. KPI tree
- Break the target outcome into measurable drivers (e.g. margin = volume × price − cost).
- Pick **one** primary KPI and 2–3 secondary ones. Define them precisely (unit, frequency, perimeter).

## 3. Type of question → method
| The question is… | Example | Tool |
|---|---|---|
| Descriptive | "What happened?" | Dashboard, decomposition |
| Predictive | "Who will default?" | ML / scorecard, out-of-sample validation |
| **Causal** | "Did the policy / event / campaign cause it?" | DiD, event study, IV, RDD, Double ML |
| Prescriptive | "What should we do?" | Causal estimate + cost model + scenarios |

The most common, and most expensive, mistake is answering a causal question with a correlation. **This step is where I add the most value.**

## 4. Identification (causal questions only)
- What is the counterfactual? Which comparison group stands for it?
- Which assumption makes the comparison valid (parallel trends, exclusion restriction, no anticipation…)?
- Which test can falsify it (pre-trends, placebo, over-identification)?

## 5. Data audit
- Source, owner, update frequency, licence.
- Coverage, missing values, breaks in definitions, outliers.
- Is the data available at decision time (no look-ahead)?

## 6. Estimation
- Baseline model first, simplest credible specification.
- Report the effect size in business units (€, %, basis points), not only coefficients.

## 7. Robustness
- Alternative specifications, windows, control groups.
- Placebo tests and sensitivity analysis: *how wrong would the assumptions need to be to change the decision?*

## 8. Governance & communication
- **Model card**: purpose, data, performance, limits, owner, review date ([template](templates/model_card.md)).
- **AI log**: what an LLM produced, what was checked, what was wrong.
- **1-page decision memo** ([template](templates/decision_memo.md)): recommendation first, confidence level, what would change my mind.
