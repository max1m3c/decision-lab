# Glossary

English | [Français](GLOSSAIRE.md)

Plain-language definitions of the terms used in this repository, in alphabetical order.

**Abnormal return.** The part of a stock's daily return that the usual drivers (the overall market, company size, value or growth style, profitability, investment) do not explain. If a sector rises 3% on a day when the model expected 1%, its abnormal return is +2%.

**AUC (area under the curve).** A score between 0.5 and 1 that measures how well a model ranks people from safest to riskiest. Pick one borrower who defaulted and one who did not: the AUC is the probability that the model gave the higher risk to the one who defaulted. 0.5 is a coin toss; 0.8 is good for credit risk.

**BODACC.** The French official bulletin of civil and commercial notices. Every opening of insolvency proceedings against a company is published there, which makes it a free, complete record of business failures.

**Calibration.** Whether predicted probabilities match what actually happens. If a model gives 1,000 borrowers a 2% default probability and about 20 of them default, the model is well calibrated. A model can rank well (good AUC) and still be badly calibrated (all its numbers too high or too low).

**CAR (cumulative abnormal return).** The sum of daily abnormal returns over a window, for example the 20 trading days after an event. A CAR of -5% means the sector did 5 points worse than expected over that period.

**Default.** In this repository, a mortgage is in default when the borrower is at least 90 days late on payments, or the home is repossessed or sold at a loss. The 90-day rule is the one used by European bank regulation (CRR, article 178).

**Down payment / LTV (loan-to-value).** LTV is the loan divided by the home's value. A buyer who pays 10% upfront has an LTV of 90%. The higher the LTV, the smaller the buyer's cushion if prices fall.

**DTI (debt-to-income).** The share of monthly income that goes to debt payments. A DTI of 45% means 45% of income is already committed to loans.

**Event study.** A method that measures how prices react to a dated piece of news, by comparing actual returns with what a model expected in the days around the event.

**Factor model (Fama-French).** A standard model of stock returns. It explains a stock's return with a few common drivers: the market, size, value vs growth, profitability and investment. Whatever these drivers do not explain is the abnormal return.

**FICO score.** The most common US credit score, from 300 to 850. Above 780 is excellent; below 660 is considered fair to poor.

**Gradient boosting.** A machine-learning method that builds hundreds of small decision trees, each one correcting the errors of the previous ones. Often very accurate on the data it learned from, harder to explain than a regression.

**House price index (HPI).** An index that tracks average home prices over time. We use the index published for each US state by the Federal Housing Finance Agency (FHFA).

**Insolvency proceedings.** In France, a court procedure opened when a company can no longer pay its debts as they fall due: safeguard (before that point), receivership (to try to save the company) or liquidation (to close it).

**Logit (logistic regression).** A regression that predicts a probability between 0 and 1, here the probability of default. Each variable gets one coefficient that can be read directly, which is why banks and regulators like it.

**Multiple testing.** If you run 49 tests at the 5% level, about 2 or 3 will look "significant" by pure chance. Checking how many significant results you would expect by chance avoids telling a story about noise.

**Out-of-time validation.** Testing a model on a later period it never saw, for example training on 2007 and 2012 loans and testing on 2017 loans. It is closer to real use than a random split, because the world changes over time.

**P-value.** The probability of seeing a result at least this large if there were no real effect. Below 0.05, the result is usually called statistically significant.

**PD (probability of default).** The probability that a borrower defaults within a given period, here 24 months.

**Placebo test.** Running the same analysis on dates when nothing special happened. If the real event gives a result no larger than these fake dates, the "effect" may be noise.

**Poisson regression.** A regression for counts, such as the number of companies failing in a month. It models the expected count, here as a rate per company at risk multiplied by the number of companies, and each coefficient reads as a percentage change.

**Recalibration.** Adjusting a model's overall level so that its average prediction matches the default rate observed on recent data, without changing how it ranks borrowers.

**Satellite model.** In a bank stress test, a separate model that links default rates to macroeconomic variables (growth, rates, unemployment), so that a macro scenario can be turned into default rates for the bank's own portfolio.

**Scenario (macroeconomic).** A coherent set of assumptions about how the economy could evolve, such as business climate, interest rates and energy prices over the next year. A stress test compares a baseline with adverse or severe scenarios.

**SIREN.** The 9-digit identifier of every French company in the national register (SIRENE), used here to link accounts, insolvency notices and sectors.

**Stress test.** Measuring what happens to a portfolio under a severe but plausible scenario. Here we use the US Federal Reserve's 2026 scenario, in which house prices fall by about 30% and unemployment reaches 10%.

**Underwater.** A home is underwater when the loan is larger than the home's current value.

**Vintage.** All loans made in the same year. "The 2024 vintage" means mortgages made in 2024.
