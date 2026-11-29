# Decision memo — 2024 mortgage originations: how much risk, where, and under stress?

**To:** Credit risk committee · **From:** Maxime Cambione · **Date:** November 2026
**Study:** [02_credit_risk](README.md) · **Data:** Freddie Mac Single-Family Loan-Level Dataset (samples 2007, 2012, 2017, 2024; performance to June 2026), FHFA state house-price index · 🇫🇷 [Version française](memo.fr.md)

## Recommendation
**Tighten monitoring and pricing on the riskiest fifth of the 2024 book, and hold capital for a default rate of at least 8% in a severe downturn.** The 2024 vintage defaults about 70% more than the 2017 vintage at baseline (1.7% vs 1.0% within 24 months). Risk is concentrated: the riskiest 20% of loans carry 64% of expected defaults. They are mainly borrowers with a FICO score of 620-699 who put down less than 10%, and first-time buyers.

## Confidence: Medium-high on ranking, medium on levels
The champion model ranks borrowers well on years it never saw (AUC 0.80 on 2017 and 0.81 on 2024 delinquencies observed so far). Levels depend on house prices and on a recalibration to 2024 data; stressed figures exclude unemployment and are therefore a lower bound.

## Key evidence
| Scenario for the 2024 book | 24-month default rate | 95% band | Loans underwater |
|---|---|---|---|
| Baseline (realized prices, then +1.6%/yr) | 1.7% | 1.5-1.8% | 0% |
| House prices −10% | 3.6% | 3.2-3.9% | 24% |
| Federal Reserve 2026 severely adverse (−30%) | **8.3%** | 7.6-9.0% | 67% |

- **Why 2024 is riskier than 2017:** about 0.3 point comes from the borrower mix (higher debt-to-income, more high-LTV loans) and 0.4 point from slower house-price growth (+5% over 24 months instead of +12%).
- **Model choice:** a logit with house prices beats gradient boosting out of time. Both rank equally (AUC ≈ 0.80), but gradient boosting underestimates 2017 and 2024 default rates by half and gives relatively *lower* PDs to the riskiest segments.
- **Without house prices, the model is wrong by a factor of 3:** trained on the 2007 crisis, it predicts 3.2% for 2017 against 1.0% observed. Adding the realized house-price path brings it to 1.1%.

## Related evidence
- Rajan, Seru & Vig (2015, *Journal of Financial Economics*) and Kiefer & Mayock (2020, FDIC): default models break when the lending environment changes → out-of-time validation and recalibration.
- Elul et al. (2010, *AER P&P*) and Ganong & Noel (2023, *QJE*): negative equity and cash-flow shocks trigger default → house prices in the model, unemployment as the main missing channel.
- Fuster et al. (2022, *Journal of Finance*): machine-learning gains are unevenly distributed across borrowers → winners and losers analysis before switching model.
- EU CRR Art. 178 and EBA/GL/2017/16: 90-days-past-due default definition, calibration on recent data with a margin of conservatism.

## What would change my mind
- 2024 delinquencies over the next quarters running well above or below the model's ranking (monitoring: observed vs predicted default rate by decile, quarterly).
- A rise in unemployment: the model would understate stressed defaults; adding state unemployment is the first improvement.

## Limits
- Freddie Mac conforming loans only (fully documented, fixed rate): not representative of jumbo, subprime or European mortgages.
- 24-month horizon, not lifetime; no loss given default, so no expected-loss amount.
- House-price scenarios are applied uniformly across states.

## Next step
Add state unemployment to the model and re-run the Fed scenario with both channels; then set up the quarterly monitoring report described in the [model card](model_card.md).
