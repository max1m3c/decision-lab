# From a vague question to a decision: my 8-step method

English | [Français](FRAMEWORK.fr.md)

Managers rarely ask well-posed questions. "Is AI a threat for our clients?" or "Why are margins down?" are starting points. These are the steps I go through before any number reaches a memo. Terms in italics are defined in the [glossary](GLOSSARY.md).

## 1. Restate the decision
Who decides, between which options, and by when? I write it in one sentence: "We must choose between A and B; the analysis should tell us which one creates more value, and how sure we can be." If no decision depends on the answer, it is monitoring, and a dashboard may be enough.

Example (study 02): "Is the 2024 mortgage book a problem?" becomes "Which 2024 loans need closer monitoring, and how much capital should we hold for a severe downturn?"

## 2. Choose the indicators
Break the outcome into measurable drivers (margin = volume × price − cost), then pick one main indicator and two or three secondary ones, each with a precise unit, frequency and scope.

## 3. Decide what kind of question it is
| The question is… | Example | Typical tool |
|---|---|---|
| Descriptive | "What happened?" | Dashboard, breakdown by segment |
| Predictive | "Who will default?" | Scoring model, tested on data it has not seen |
| Causal | "Did the policy, event or campaign cause it?" | Difference-in-differences, *event study*, instrumental variables, regression discontinuity |
| Prescriptive | "What should we do?" | A causal estimate, a cost model and scenarios |

The most common and most expensive mistake is to answer a causal question with a correlation: "customers who got the discount bought more" does not mean the discount made them buy more. Telling these apart is the core of my training in econometrics.

## 4. Check what makes the comparison valid (causal questions)
What would have happened without the event? Which group stands in for that? Which assumption makes the comparison fair (for example, that both groups were on the same trend before), and which test could prove it wrong (a *placebo test*, pre-event trends)?

## 5. Audit the data
Who produces it, how often, under which licence? What is missing, where do definitions change, which values look wrong? Would the data have been available at the time of the decision, or does it use information from the future?

## 6. Estimate
Start with the simplest credible model. Report the effect in business units (euros, percentage points, number of defaults per 10,000 loans), not only as coefficients.

## 7. Stress-test the result
Try other specifications, time windows and comparison groups. Ask how wrong the assumptions would have to be to change the decision. Count how many "significant" results chance alone would produce (*multiple testing*).

## 8. Write it up with its limits
A one-page memo ([template](templates/decision_memo.md)) with the recommendation first, a confidence level and what would change my mind. For a model, a model card ([template](templates/model_card.md)) with its purpose, data, performance, limits and monitoring. An AI log that records what an AI tool produced and what was wrong.
