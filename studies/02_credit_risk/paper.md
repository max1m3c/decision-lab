# Mortgage default risk across US vintages: house prices, out-of-time validation and a 2026 stress scenario

**Maxime Cambione**, Université Grenoble Alpes (MIASHS, Business & Data Analytics) · Working paper, November 2026

English | [Français](paper.fr.md) · [Study README](README.md) · [Decision memo](memo.md) · [Model card](model_card.md) · [Code](src/)

---

## Abstract

This paper estimates the probability that a US mortgage defaults within two years of its first payment, using loan-level data from Freddie Mac for loans originated in 2007, 2012, 2017 and 2024. A logistic regression trained on the 2007 and 2012 vintages and tested on 2017 ranks loans well (AUC 0.80). Without house prices, however, it predicts three times too many defaults on 2017 loans, because it learned the level of risk from the 2007 crisis. Adding the change in state house prices over the two-year window fixes the level: the predicted-to-observed ratio falls from 3.16 to 1.13. Two gradient boosting challengers fit the training data better but predict about half the observed defaults on later vintages. After recalibrating the level to the 1.71% observed on 2024 loans with complete windows (95% Clopper-Pearson interval 1.54% to 1.89%), the model projects a two-year default rate of 1.7% for the 2024 vintage at baseline, 3.6% if house prices fall 10% and 8.3% under the house-price path of the Federal Reserve's 2026 severely adverse scenario. Because the model has no unemployment variable, the stressed figure is a floor.

**Keywords:** mortgage default, credit scoring, logistic regression, gradient boosting, out-of-time validation, recalibration, house prices, stress testing.
**JEL codes:** G21, G51, R31, C25, C53.

---

## 1. Introduction

Banks must estimate how many of their loans will not be repaid. Those estimates set provisions, regulatory capital and loan pricing. US mortgages originated in 2024 combine high rates (median 6.6% in the sample, above 2007) with borrowers who devote more of their income to debt (median debt-to-income of 40%, against 36% in 2017). A risk committee would ask: should we worry, about which loans, and how bad could it get?

Answering requires a model that works on vintages it has not seen. Default models are known to fail when the lending environment changes (Rajan, Seru and Vig 2015). The paper therefore trains on two contrasting vintages (the 2007 crisis and calm 2012), tests on 2017, and only then applies the model to 2024. Three findings stand out:

1. **House prices drive the level.** Without them, the model is right about who is riskier but wrong by a factor of three about how many default.
2. **Machine learning does not help here.** Gradient boosting ranks no better on later vintages and under-predicts defaults by half, because it cannot carry an aggregate shift from one period to another.
3. **The 2024 vintage is riskier than 2017** (1.7% against 1.0%). About half of the gap comes from borrowers, the other half from slower house-price growth. Under a severe house-price fall, defaults could reach at least 8%.

---

## 2. Related literature

**Why borrowers default.** Option-based models treat default as the exercise of a put option when the home's value falls below the loan (Deng, Quigley and Van Order 2000). Empirically, negative equity is necessary but not sufficient. Most defaults combine negative equity with a liquidity shock, such as job loss, illness or divorce: the "double trigger" (Foote, Gerardi and Willen 2008; Elul et al. 2010; Ganong and Noel 2023). House prices therefore enter any credible default model, and unemployment should too.

**Loan quality across vintages.** Demyanyk and Van Hemert (2011) show that the quality of US subprime loans deteriorated steadily before 2007, but rising house prices masked the deterioration. A model that ignores house prices confuses the two.

**Model failure and validation.** Rajan, Seru and Vig (2015) show that default models estimated in one regime systematically under-predict defaults when lending practices change. Kiefer and Mayock (2020) document the same for mortgage models across the 2000s. European guidelines require PDs to be estimated on representative data and adjusted with a margin of conservatism (EBA/GL/2017/16).

**Machine learning in credit scoring.** Lessmann et al. (2015) benchmark dozens of classifiers on credit data and find that ensembles often rank better than logistic regression. Fuster, Goldsmith-Pinkham, Ramadorai and Walther (2022) show that machine-learning gains in mortgage scoring are unevenly shared across borrower groups.

**Regulatory definitions.** Default is defined as 90 days past due or unlikely to pay (CRR, article 178; EBA/GL/2016/07). The house-price scenario follows the Federal Reserve's 2026 supervisory stress-test scenarios.

---

## 3. Data

### 3.1 Sources

- **Freddie Mac Single-Family Loan-Level Dataset, sample files.** 50,000 loans drawn at random for each of the vintages 2007, 2012, 2017 and 2024. They include origination characteristics and monthly performance up to June 2026. The data cannot be redistributed; only aggregated results are published.
- **FHFA House Price Index**, quarterly, by state (all-transactions, from the FHFA master file).

### 3.2 Default definition

For loan $i$ with first payment date $f_i$, the target is

$$
D_i = \mathbf{1}\left\lbrace \exists\, a \le 24 : \text{dlq}_{i,a} \ge 3 \ \lor\ \text{REO}_{i,a} \ \lor\ \text{ZBC}_{i,a} \in \lbrace 02, 03, 09, 15 \rbrace \right\rbrace,
$$

where $a$ is the loan age in months, $\text{dlq} \ge 3$ means 90 days or more past due, REO means the lender has taken the property, and the zero-balance codes denote loans ending through a third-party sale, a short sale or charge-off, an REO disposition or a note sale. A loan repaid early without problems (ZBC 01) counts as no default: the target is "default within 24 months", with prepayment treated as a censoring event that ends the risk.

**Complete windows only.** A loan is used to measure default only if its 24-month window has been fully observed: $f_i + 23 \text{ months} \le$ June 2026. For the 2024 vintage this keeps 20,942 loans with a first payment by August 2024. A first version of the code also counted loans with incomplete windows. This overweighted loans that ended early, a censoring bias that understated the 2024 rate (2.7% then, against 1.7% once corrected; see the AI log).

**Exclusions.** In 2012, 35% of loans were HARP refinancings for underwater borrowers, with no reported debt-to-income ratio. They are excluded, as are loans with missing credit score, LTV, rate or house-price data.

### 3.3 Descriptive statistics

| | 2007 | 2012 | 2017 | 2024 |
|---|---|---|---|---|
| Loans in sample | 50,000 | 50,000 | 50,000 | 50,000 |
| With complete 24-month window | 49,962 | 49,242 | 49,919 | 20,949 |
| Defaults within 24 months | 3,093 | 378 | 518 | 358 |
| Default rate | 6.19% | 0.77% | 1.04% | 1.71% |
| Prepaid within 24 months | 24.0% | 10.7% | 13.8% | 24.4% |
| HARP share | 0% | 34.8% | 3.6% | 0% |
| Median credit score (FICO) | 732 | 773 | 752 | 763 |
| Median LTV | 77 | 76 | 80 | 80 |
| Median DTI | 37 | 31 | 36 | 40 |
| Median rate | 6.38% | 3.75% | 4.23% | 6.63% |
| Mean state house-price change over the window | -12.8% | +12.5% | +11.6% | +5.5% |

![Share of loans in default within 2 years, by vintage](results/default_rate_by_vintage.png)

---

## 4. Models

### 4.1 Variables

| Variable | Definition |
|---|---|
| Credit score | FICO in six bands (<620, 620-659, 660-699, 700-739, 740-779, 780+), reference 740-779 |
| LTV | loan-to-value at origination in five bands (≤60, 60-80, 80-90, 90-95, >95), reference 60-80 |
| DTI | debt-to-income in five bands (≤30, 30-36, 36-43, 43-50, >50) plus "missing", reference ≤30 |
| SATO | spread at origination: loan rate minus the median rate of loans of the same vintage and quarter, in points |
| Occupancy, purpose, first-time buyer, property type | categorical |
| Multiple borrowers, retail channel, term ≤ 20 years, 2-4 units | indicators |
| House-price change $\text{HPA}_i$ | $100\left(\frac{\text{HPI}_{s(i),q_1}}{\text{HPI}_{s(i),q_0}} - 1\right)$, with $q_0$ the origination quarter and $q_1$ the quarter in which the loan reaches age 24 |
| Mark-to-market LTV | $\text{LTV}_i / (1 + \text{HPA}_i/100)$, in three bands (≤80, 80-100, >100) |

SATO captures risk that the lender priced but the other variables miss. Bands make the effect of each variable flexible and readable as a scorecard, and missing DTI keeps its own group.

**Important.** $\text{HPA}_i$ uses prices realised **after** origination. The model is therefore meant for portfolio monitoring, provisioning and stress testing, where house-price paths are given by a scenario. It is not meant for approving loans.

### 4.2 Logistic regression (models A and B)

$$
\Pr(D_i = 1 \mid x_i) = \sigma(x_i'\beta) = \frac{1}{1 + e^{-x_i'\beta}},
$$

estimated by maximum likelihood (statsmodels) on the 2007 and 2012 vintages (81,516 loans, 3,156 defaults). Each coefficient reads as an odds ratio $e^{\beta_k}$. Model A uses only origination characteristics; model B adds $\text{HPA}_i$ (continuous) and the mark-to-market LTV bands.

### 4.3 Gradient boosting challengers

The challenger is the same additive tree model as in the other studies, $\hat p(x) = \sigma\big(F_0 + \nu \sum_m h_m(x)\big)$, fitted to the logistic loss. The implementation is scikit-learn `HistGradientBoostingClassifier` with learning rate 0.05, up to 600 trees with early stopping (20% validation, 30 rounds without improvement), 15 leaves, at least 100 loans per leaf and an L2 penalty of 1. It uses the raw variables (FICO, LTV, DTI, SATO, HPA, mark-to-market LTV) and native categories. There are two versions:

- **free**: no constraints;
- **monotone**: risk forced to decrease with FICO and HPA, and to increase with LTV, DTI, SATO and mark-to-market LTV, as economic intuition and supervisors expect.

### 4.4 Evaluation

- **Ranking**: AUC, and Gini $= 2\,\text{AUC} - 1$.
- **Level**: predicted divided by observed default rate.
- **Accuracy of probabilities**: Brier score $\frac{1}{n}\sum_i (\hat p_i - D_i)^2$.
- **Calibration by decile**: observed and predicted rates within each tenth of predicted risk.

### 4.5 Recalibration on the 2024 vintage

The model's level is aligned with the default rate observed on 2024 loans with complete windows by a single shift $c$ on the log-odds scale, which leaves the ranking unchanged:

$$
\tilde p_i = \sigma\big(\operatorname{logit}(\hat p_i) + c\big), \qquad \frac{1}{n}\sum_i \tilde p_i = \hat\pi_{2024}.
$$

The uncertainty on $\hat\pi_{2024} = k/n$ is given by the exact Clopper-Pearson interval (Clopper and Pearson 1934):

$$
\left[\, B\!\left(\tfrac{\alpha}{2};\, k,\, n-k+1\right),\ B\!\left(1-\tfrac{\alpha}{2};\, k+1,\, n-k\right) \right],
$$

where $B(q; a, b)$ is the $q$-quantile of a Beta$(a,b)$ distribution. The shift is computed for the central rate and for both bounds, which gives a range for every projection.

### 4.6 Scenarios for the 2024 vintage

All 50,000 loans of 2024 are scored with three house-price paths over their first 24 months:

- **baseline**: realised state prices up to the last available quarter, then +1.6% a year (FHFA year-on-year growth, January 2026);
- **-10%**: a uniform 10% fall over the window;
- **Fed severe**: a 30% fall, the house-price path of the Federal Reserve's 2026 severely adverse scenario.

HPA and the mark-to-market LTV are recomputed for each path.

---

## 5. Results

### 5.1 Logistic models: house prices fix the level

| Model | Sample | Loans | Defaults | Observed | Predicted / observed | AUC | Brier |
|---|---|---|---|---|---|---|---|
| A (origination only) | Train 2007+2012 | 81,516 | 3,156 | 3.87% | 1.00 | 0.862 | 0.0335 |
| A | Test 2017 | 48,095 | 482 | 1.00% | **3.16** | 0.796 | 0.0111 |
| A | 2024 (complete) | 20,942 | 358 | 1.71% | 1.94 | 0.815 | 0.0171 |
| B (+ house prices) | Train 2007+2012 | 81,516 | 3,156 | 3.87% | 1.00 | 0.888 | 0.0323 |
| B | Test 2017 | 48,095 | 482 | 1.00% | **1.13** | 0.800 | 0.0098 |
| B | 2024 (complete) | 20,942 | 358 | 1.71% | 0.92 | 0.809 | 0.0163 |

Both models rank 2017 loans equally well. Model A learned its level mostly from 2007, when prices fell 13% on average, so it expects crisis-level defaults everywhere. Model B attributes that level to prices and adjusts when prices rise.

![Predicted vs actual default rate by risk group, 2017 loans](results/calibration_oot_2017.png)

**Selected odds ratios, model B** (95% intervals in `results/logit_odds_ratios.csv`):

| Variable | Odds ratio |
|---|---|
| FICO < 620 (vs 740-779) | 9.77 |
| FICO 620-659 | 5.72 |
| FICO 660-699 | 3.62 |
| FICO 780+ | 0.46 |
| LTV > 95 (vs 60-80) | 2.52 |
| LTV ≤ 60 | 0.43 |
| DTI > 50 (vs ≤ 30) | 2.07 |
| DTI missing | 1.87 |
| SATO, per point | 1.89 |
| Cash-out refinance (vs purchase) | 1.50 |
| Multiple borrowers | 0.49 |
| Mark-to-market LTV > 100 (vs ≤ 80) | 1.56 |
| House-price change, per point | 0.957 |

Each extra point of house-price growth over two years lowers the odds of default by about 4%. Being underwater raises them by a further 56%, on top of the effect of prices themselves. A second borrower halves the odds, consistent with the double-trigger view: two incomes make a liquidity shock less likely to be fatal.

### 5.2 Gradient boosting challengers

| Model | AUC train | AUC 2017 | Pred / obs 2017 | AUC 2024 | Pred / obs 2024 |
|---|---|---|---|---|---|
| Logistic B (retained) | 0.888 | 0.800 | 1.13 | 0.809 | 0.92 |
| Gradient boosting, free | 0.914 | 0.791 | 0.46 | 0.801 | 0.54 |
| Gradient boosting, monotone | 0.901 | 0.797 | 0.39 | 0.797 | 0.47 |

Boosting fits the training vintages better and ranks the new vintages no better. It predicts about half the observed defaults. Permutation importance shows that it relies on FICO (AUC drop 0.155) and multiple borrowers (0.069), and barely on house prices (0.013). HPA takes few distinct values (one per state and quarter), and trees split on it as a categorical-like variable without extrapolating the aggregate shift between 2007 and calmer years.

Relative to logistic B, the monotone model gives relatively lower risk to borrowers with FICO 660-739 and small down payments, and relatively higher risk to the safest borrowers (FICO 780+, LTV ≤ 60). Switching would thus under-price the riskiest loans, a distributional effect of the kind described by Fuster et al. (2022).

### 5.3 The 2024 vintage

**Recalibration.** 358 defaults among 20,942 complete loans: $\hat\pi_{2024} = 1.71\%$ (95% interval 1.54% to 1.89%). The raw model gives 1.57%, so $c = +0.088$.

**Scenarios** (all 50,000 loans of 2024):

| Scenario | Mean HPA over 24 months | Share underwater | Default rate | Range | Multiple of baseline |
|---|---|---|---|---|---|
| Baseline | +5.4% | 0.0% | 1.66% | 1.49% to 1.84% | 1.0 |
| House prices -10% | -10% | 23.5% | 3.56% | 3.22% to 3.93% | 2.1 |
| Fed severe: house prices -30% | -30% | 67.2% | 8.28% | 7.57% to 9.04% | 5.0 |

![Projected 2024 default rate by scenario](results/proj_scenarios.png)

The Fed scenario also pushes unemployment to 10%, which the model cannot represent; 8.3% is a floor.

**Why 2024 is riskier than 2017.**

| Step | Default rate |
|---|---|
| 2017 loans, observed | 1.00% |
| 2024 borrowers with 2017 house-price growth (+11.6%) | 1.26% |
| 2024 borrowers with baseline house prices (+5.4%) | 1.66% |

About 0.3 point comes from the borrowers themselves (more debt, smaller down payments, plus the recalibration) and 0.4 point from slower house-price growth.

**Where the risk sits.** The riskiest 10% of loans carry 45% of expected defaults, and the riskiest 20% carry 64%. Borrowers with FICO 620-699 are at 4% to 5% at baseline and 20% to 23% in the severe scenario. Combined with a down payment below 10%, they reach 7% to 11% at baseline. First-time buyers (38% of the book) are at 2.1%, against 1.4% for other borrowers.

![Projected chance of default for 2024 loans, by credit score and down payment](results/pd_heatmap_2024.png)

**Early-warning check.** Among the 29,038 loans of 2024 not yet observed for two years, 360 have already defaulted. The model, which never saw these outcomes, had ranked them as risky (AUC 0.81).

---

## 6. Discussion and limits

**Ranking versus level.** As in the French corporate study of this repository (study 03), firm or borrower characteristics rank risk well across periods, while the level depends on aggregate conditions. Here the aggregate variable is house prices; in study 03 it is the business climate, rates and energy. A model that leaves out the aggregate driver will carry the level of its training period into the future, which is the failure Rajan, Seru and Vig (2015) describe.

**Why the regression beats boosting here, unlike in study 03.** The level must be extrapolated from a crisis vintage to calm ones through one continuous aggregate variable. A logistic regression extrapolates linearly in the log-odds; trees cannot extrapolate beyond the values they split on. In study 03, the training design does not require such an extrapolation and interactions between ratios matter more, so boosting wins there.

**Limits.**

1. Only standard fixed-rate loans bought by Freddie Mac; not representative of riskier US loans or European mortgages.
2. A two-year horizon, not lifetime; no loss given default, so no monetary loss estimate.
3. Scenarios apply the same price change to every state.
4. No unemployment or income variable, so stressed figures are floors.
5. Prepayment is treated as no default rather than modelled as a competing risk.

**Extensions.** Add state unemployment, a key trigger of default; model prepayment and default jointly as competing risks; extend to lifetime PD and LGD for IFRS 9 or CECL provisioning.

---

## 7. Conclusion

A transparent logistic model with house prices ranks mortgage risk well on vintages it never saw and gets the level right once prices are included. Machine learning does not improve ranking out of time and halves the predicted level. For the 2024 vintage, the model projects 1.7% of defaults within two years at baseline, about 70% more than for 2017 loans, and at least 8.3% under a 30% house-price fall. The riskiest fifth of loans carries almost two thirds of expected defaults, which is where monitoring and pricing should focus.

---

## References

- Clopper, C. J., and Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika*, 26(4), 404-413.
- Demyanyk, Y., and Van Hemert, O. (2011). Understanding the subprime mortgage crisis. *Review of Financial Studies*, 24(6), 1848-1880.
- Deng, Y., Quigley, J. M., and Van Order, R. (2000). Mortgage terminations, heterogeneity and the exercise of mortgage options. *Econometrica*, 68(2), 275-307.
- Elul, R., Souleles, N. S., Chomsisengphet, S., Glennon, D., and Hunt, R. (2010). What "triggers" mortgage default? *American Economic Review: Papers & Proceedings*, 100(2), 490-494.
- European Banking Authority (2016). Guidelines on the application of the definition of default (EBA/GL/2016/07).
- European Banking Authority (2017). Guidelines on PD estimation, LGD estimation and the treatment of defaulted exposures (EBA/GL/2017/16).
- Federal Reserve Board (2026). 2026 Stress Test Scenarios.
- Foote, C. L., Gerardi, K., and Willen, P. S. (2008). Negative equity and foreclosure: Theory and evidence. *Journal of Urban Economics*, 64(2), 234-245.
- Fuster, A., Goldsmith-Pinkham, P., Ramadorai, T., and Walther, A. (2022). Predictably unequal? The effects of machine learning on credit markets. *Journal of Finance*, 77(1), 5-47.
- Ganong, P., and Noel, P. (2023). Why do borrowers default on mortgages? *Quarterly Journal of Economics*, 138(2), 1001-1065.
- Kiefer, H., and Mayock, T. (2020). Why do models that predict failure fail? FDIC Center for Financial Research Working Paper 2020-05.
- Lessmann, S., Baesens, B., Seow, H.-V., and Thomas, L. C. (2015). Benchmarking state-of-the-art classification algorithms for credit scoring: An update of research. *European Journal of Operational Research*, 247(1), 124-136.
- Rajan, U., Seru, A., and Vig, V. (2015). The failure of models that predict failure: Distance, incentives, and defaults. *Journal of Financial Economics*, 115(2), 237-260.
- Regulation (EU) No 575/2013 (Capital Requirements Regulation), article 178.

---

## Appendix A. Reproduction

```bash
uv run python studies/02_credit_risk/src/load.py            # needs data/raw/freddie/sample_YYYY/
uv run python studies/02_credit_risk/src/model.py           # needs data/raw/fhfa/hpi_master.csv
uv run python studies/02_credit_risk/src/challenger.py
uv run python studies/02_credit_risk/src/project.py
```

Freddie Mac data require free registration on Freddie Mac Clarity and cannot be redistributed.

## Appendix B. Use of AI

Code and text were drafted with an AI assistant (Claude) and checked by running every step on the real data and by out-of-time tests. The issues found, including the censoring bias of Section 3.2, are listed in [ai_log.md](ai_log.md).
