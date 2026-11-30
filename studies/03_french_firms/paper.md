# Corporate insolvency risk in France, 2018-2027: firm-level scoring, macro-financial drivers and stress scenarios from open data

**Maxime Cambione**, Université Grenoble Alpes (MIASHS, Business & Data Analytics) · Working paper, November 2026

English | [Français](paper.fr.md) · [Study README](README.md) · [Decision memo](memo.md) · [Model card](model_card.md) · [Code](src/)

---

## Abstract

This paper builds a two-layer model of corporate insolvency risk in France using open data only, in the way banks combine firm scores with macro "satellite" models in stress tests. The first layer is a firm-level probability of default. I link 6.6 million sets of annual accounts (2016-2025) to 410,000 insolvency openings published in the BODACC (2018-2026) and score about one million companies on fixed dates. A gradient boosting classifier trained on 2018 and 2023 reaches an out-of-time AUC of 0.84 (2024) and 0.83 (2025); the riskiest decile captures half of subsequent insolvencies. The time elapsed since a company's latest published accounts is the single most informative variable: firms whose accounts are more than 18 months old fail at about three times the rate of regular filers (2.9% against 0.8% to 1.0%). The second layer is a Poisson regression of monthly insolvencies in 13 sectors on lagged public macro-financial series. Estimated up to December 2023, it reproduces the 2024 and 2025 totals within 2%, against errors of about -25% without macro variables and -10% for a persistence benchmark, but it overestimates 2026 by 11%. A 10-point fall in the INSEE business climate raises insolvencies by about 15%; one point of 3-month Euribor by about 4% (12% in real estate). In a severe 2027 scenario calibrated on 2009, insolvencies would be 25% above the baseline.

**Keywords:** corporate default, insolvency, credit scoring, gradient boosting, Poisson regression, stress testing, macro-financial linkages, France.
**JEL codes:** G33, G21, C25, C53, E44.

---

## 1. Introduction

French business failures fell by more than a third during the COVID-19 crisis, then rose to record numbers in 2024 and 2025. For a bank lending to small and mid-sized firms, two questions follow. Which clients are most likely to fail next? And how many failures should it plan for if the economy worsens? The first question is about **ranking** firms; the second is about the **level** of risk and how it moves with the business cycle. Credit-risk research shows that the two need different tools: firm-level accounting data rank firms well, but aggregate factors are needed to explain why default rates rise and fall together (Duffie, Saita and Wang 2007; Jacobson, Lindé and Roszbach 2013).

This paper answers both questions for France with public data only. It makes three contributions.

1. **A reproducible open-data pipeline.** Company accounts published by the Ministry of the Economy are linked to every insolvency opening published in the official bulletin (BODACC), parsed from raw archives, and to the national business register (SIRENE). Yearly counts match official statistics.
2. **A firm-level score evaluated on later years.** Scoring every firm on a fixed date, rather than following each set of accounts, makes firms that stop filing visible. This turns out to be the strongest predictor of failure.
3. **A macro satellite model with transparent specification search.** Monthly sector insolvencies are linked to business climate, interest rates, energy prices and unemployment. All specifications tried are reported with their out-of-sample errors, and the model is used to translate 2027 scenarios into sector multipliers for the firm scores.

The rest of the paper is organised as follows. Section 2 reviews the literature. Section 3 describes the institutional setting and the data. Section 4 presents the firm-level model and Section 5 the sector-level macro model. Section 6 runs the stress scenarios. Section 7 discusses robustness and limits, and Section 8 concludes.

---

## 2. Related literature

**Accounting-based failure prediction.** Altman (1968) introduced discriminant analysis on financial ratios (the Z-score); Ohlson (1980) replaced it with a logistic regression giving probabilities of bankruptcy. Both rely on the same families of ratios used here: leverage, liquidity, profitability and activity. Shumway (2001) showed that single-period models are biased and proposed a discrete-time hazard model, estimated as a logit on firm-year observations. The fixed-date panel of Section 4 follows that logic.

**Common factors and default clustering.** Duffie, Saita and Wang (2007) model default intensities of US firms as functions of firm-specific variables (distance to default, stock returns) and macro variables (Treasury rates, S&P 500 returns). Das, Duffie, Kapadia and Saita (2007) show that defaults cluster in time more than these covariates explain. Duffie, Eckner, Horel and Saita (2009) attribute the excess clustering to an unobserved common "frailty" factor. For the sector model, this implies that sectors share common shocks; standard errors must allow for it.

**Firm data plus macro data for bank loans.** Carling, Jacobson, Lindé and Roszbach (2007) and Jacobson, Lindé and Roszbach (2013) estimate default models on Swedish bank loans. Firm ratios rank firms, while the output gap, interest rates and inflation are needed to match the time variation of default rates. Bonfim (2009) finds the same on Portuguese firms. Banks' stress tests implement this as a two-layer structure: firm or portfolio scores, plus "satellite" models that map macro scenarios into default rates.

**Financial conditions.** Gilchrist and Zakrajšek (2012) show that the part of corporate credit spreads not explained by expected defaults, the excess bond premium, predicts economic activity. Market-based indicators (spreads, volatility) are therefore natural candidates. They are tested in Section 5.

**The French post-COVID context.** The French Treasury estimates that about 40,000 failures were avoided between March 2020 and October 2021 thanks to State-guaranteed loans (PGE), deferrals and the solidarity fund. The Banque de France documents the energy price shock of 2021-2022 and the rise in rates on new loans to SMEs after 2022. Both effects are tested as drivers.

**Validation practice.** Out-of-time validation and recalibration follow the logic of Rajan, Seru and Vig (2015), who show that default models fail when the data-generating process changes, and of the European Banking Authority guidelines on PD estimation (EBA/GL/2017/16).

---

## 3. Institutional setting and data

### 3.1 Insolvency proceedings in France

French law provides three collective proceedings, opened by a commercial or judicial court:

- **safeguard** (*sauvegarde*), for a company in difficulty that can still pay its debts as they fall due;
- **receivership** (*redressement judiciaire*), for a company that cannot pay its due debts with its available assets (*cessation des paiements*) but may be saved;
- **liquidation** (*liquidation judiciaire*), when recovery is manifestly impossible.

Every opening judgment is published in the BODACC (*Bulletin officiel des annonces civiles et commerciales*). In the EU prudential framework, the opening of such proceedings is an "unlikeliness to pay" event and therefore a default (CRR, article 178). The target in this paper is thus a subset of regulatory default.

### 3.2 Sources

| Source | Content | Coverage | Size used |
|---|---|---|---|
| Ratios from annual accounts (Ministry of the Economy, built from INPI filings, open data) | 13 financial ratios, sales, EBITDA, net income, type of accounts, confidentiality | Closing dates 2016-2025 | 6.6 million sets of accounts, 1.6 million companies |
| BODACC, series C (DILA bulk archive) | Insolvency notices: SIREN, date of judgment, nature, court | 2018 to November 2026 | 1.45 million notices, 410,000 opening judgments |
| SIRENE register of legal units (INSEE) | Sector (NAF), creation date, legal form, status | Current file | 1.6 million companies with accounts |
| INSEE business climate (idbank 001565530) | Composite indicator, mean 100, standard deviation 10 | Monthly, 2016-2026 | |
| OECD and IMF series via FRED | 3-month Euribor, unemployment rate (France), EU natural gas price, 10-year yields (France, Germany), VIX | Monthly, 2016-2026 | |

The BODACC was parsed from the yearly and daily XML archives of the DILA. Nested archives were unpacked recursively; two daily files of 2024 (out of about 255) were in 7z format and are missing.

**Validation of counts.** Opening judgments with a valid SIREN number total 49,494 in 2019 and 31,208 in 2020, against about 50,000 and 31,000 failures reported by the French Treasury.

**Coverage.** Many failing companies are very small, file under confidentiality or stop filing before they fail. Only about one company in three entering proceedings has ever published accounts in the open data, and about one in five has accounts closed less than 54 months before. All rates in this paper refer to companies with published accounts. They are not national failure rates.

### 3.3 Notation

| Symbol | Meaning |
|---|---|
| $i$, $s$, $t$ | company, sector (NAF section), month |
| $T$ | scoring date |
| $y_{iT} \in \lbrace 0,1 \rbrace$ | 1 if an insolvency proceeding opens for company $i$ in $(T, T+12\text{ months}]$ |
| $x_{iT}$ | firm covariates known at $T$ |
| $Y_{st}$ | number of companies of sector $s$ entering proceedings in month $t$ |
| $N_{st}$ | number of companies of sector $s$ at risk at the start of month $t$ |
| $z_t$ | vector of macro drivers known at the start of month $t$ |
| $\sigma(u) = 1/(1+e^{-u})$ | logistic function |

---

## 4. Firm-level model

### 4.1 Design: scoring on fixed dates

The first version of the study followed each set of accounts: a company defaulted if proceedings opened 6 to 18 months after the closing date. This design is blind to companies that stop filing before they fail. The final version scores **every company on fixed dates**, as a bank reviews its portfolio. The dates are $T \in \lbrace$1 July 2018, ..., 1 July 2025$\rbrace$, plus 1 January 2026 for the projection.

At each date $T$, company $i$ enters the population if:

1. it has at least one set of accounts closed in $(T-54, T-6]$ months. Accounts are published several months after closing, so those closed in the last 6 months are not yet usable;
2. it is not recorded as ceased in SIRENE before $T$;
3. no insolvency proceeding opened for it in $(T-24, T]$ months, so that companies already in proceedings are not counted as new defaults.

The latest eligible accounts provide the ratios. The target is

$$
y_{iT} = \mathbf{1}\left\lbrace \exists\ \text{opening judgment for } i \text{ in } (T,\ T+12] \right\rbrace .
$$

Each date has between 852,000 (2018) and 984,000 (2024) companies, with observed 12-month default rates of 1.06% (2018), 0.67% (2020, COVID support), 1.43% (2023) and 1.44% (2024).

### 4.2 Covariates

| Group | Variables |
|---|---|
| Financial ratios (13) | debt over equity, liquidity ratio, asset obsolescence, equity over total assets, working capital in days of sales, interest coverage, cash flow over sales, repayment capacity, EBITDA margin, pre-tax current result over sales, inventory days, customer days, supplier days |
| Size and dynamics | log of sales, sales growth since previous accounts (when 10 to 14 months apart), no-sales flag |
| Distress flags | net loss, negative EBITDA |
| Type of filing | simplified accounts, partly confidential accounts, previous accounts available |
| **Filing behaviour** | months since the closing of the latest accounts, latest accounts older than 21 months, number of accounts filed in the last four years |
| Firm characteristics | age, sector (NAF section), legal form |

Two SIRENE fields are **deliberately excluded**: the employee size band and the active or ceased status. They are current values, updated after the events of interest, and would leak information from the future.

### 4.3 Estimators

**Logistic scorecard (benchmark).** Each continuous ratio $x_k$ is cut into five groups at the quintiles of the training sample, plus a "missing" group. The model is

$$
\Pr(y_{iT}=1 \mid x_{iT}) = \sigma\left( \beta_0 + \sum_{k} \sum_{g} \beta_{kg}\, \mathbf{1}\lbrace x_{ik} \in g \rbrace + \gamma' w_{iT} \right),
$$

where $w_{iT}$ contains the flags and categorical variables. It is estimated by penalised maximum likelihood (L2 penalty, $C=1$). This is the format of bank scorecards: each group carries a readable number of points.

**Gradient boosting (retained).** The score is an additive model of $M$ regression trees $h_m$ on the log-odds scale (Friedman 2001):

$$
F_M(x) = F_0 + \nu \sum_{m=1}^{M} h_m(x), \qquad \hat p(x) = \sigma\big(F_M(x)\big),
$$

where each tree $h_m$ is fitted to the gradient of the logistic loss

$$
L = -\sum_i \Big[ y_i \log \hat p(x_i) + (1-y_i) \log\big(1-\hat p(x_i)\big) \Big]
$$

evaluated at $F_{m-1}$. Implementation: scikit-learn `HistGradientBoostingClassifier`, which bins continuous variables into histograms and handles missing values and categories natively. The settings are a learning rate $\nu = 0.05$, at most 500 trees with early stopping on a 15% validation split, 31 leaves per tree, at least 200 companies per leaf and an L2 penalty of 1. Boosting can capture interactions that the scorecard misses, for instance high leverage being more dangerous when liquidity is low.

### 4.4 Out-of-time evaluation

| Role | Scoring dates | Outcomes observed | Reason |
|---|---|---|---|
| Training | 1 July 2018, 1 July 2023 | July 2018 - June 2019; July 2023 - June 2024 | one date before COVID, one after the support measures |
| Test | 1 July 2024 | July 2024 - June 2025 | never used for estimation |
| Check | 1 July 2025 | July 2025 - June 2026 | most recent complete year |
| Projection | 1 January 2026 | 2026 | |

The dates 2019 to 2022 are not used for training: their outcome windows fall in the support period or in the catch-up that followed.

**Ranking.** The AUC is the probability that a randomly chosen defaulter has a higher score than a randomly chosen non-defaulter. With $n_1$ defaulters, $n_0$ non-defaulters and $R_1$ the sum of the ranks of defaulters' scores (Hanley and McNeil 1982):

$$
\text{AUC} = \frac{1}{n_1 n_0} \sum_{i:\,y_i=1} \sum_{j:\,y_j=0} \Big[ \mathbf{1}\lbrace \hat p_i > \hat p_j \rbrace + \tfrac{1}{2} \mathbf{1}\lbrace \hat p_i = \hat p_j \rbrace \Big] = \frac{R_1 - n_1(n_1+1)/2}{n_1 n_0}.
$$

The **capture rate** is the share of defaulters among the 10% of companies with the highest scores.

**Level.** The calibration ratio is $\sum_i \hat p_i / \sum_i y_i$; a value of 1 means the model predicts the right number of defaults.

### 4.5 Recalibration

The ranking of a score can stay stable while the overall level of defaults moves with the economy. Following common practice and EBA/GL/2017/16, the level is adjusted with a single shift $c$ on the log-odds scale, which leaves the ranking unchanged:

$$
\tilde p_i = \sigma\big(\operatorname{logit}(\hat p_i) + c\big), \qquad \text{with } c \text{ such that } \frac{1}{n}\sum_i \tilde p_i = \bar y_{\text{ref}},
$$

where $\bar y_{\text{ref}}$ is the default rate observed on the most recent complete year. $c$ is found by bisection. The shift is fitted on 2024 outcomes and checked on 2025; for the projection, it is fitted on 2025 outcomes ($c = 0.071$).

### 4.6 Results

**First version (accounts-based).** On accounts closed in 2023 and 2024, the scorecard reaches an AUC of 0.82 and gradient boosting 0.85 and 0.84. The riskiest decile captures 54% of defaults in 2024.

**Final version (fixed dates).**

| Model (gradient boosting) | AUC 2024 | AUC 2025 | Captured by top 10%, 2024 | Predicted / observed 2025, before recalibration |
|---|---|---|---|---|
| Accounts only | 0.819 | 0.810 | 45.3% | 0.81 |
| + filing behaviour (retained) | **0.842** | **0.829** | **49.8%** | 0.94 |
| + sector insolvency rate over the previous 6 months | 0.841 | 0.828 | 49.6% | 0.98 |

After recalibration on 2024 outcomes, the ratio of predicted to observed defaults in 2025 moves from 0.94 to 1.04.

**Filing behaviour.** Default rate within 12 months of 1 July 2024, by months since the closing of the latest accounts:

| Months since latest accounts | Companies | Default rate |
|---|---|---|
| 6-12 | 583,068 | 0.84% |
| 12-18 | 112,618 | 0.97% |
| 18-24 | 106,405 | 2.90% |
| 24-36 | 96,389 | 2.86% |
| 36 and more | 85,733 | 2.74% |

The jump after 18 months corresponds to a missing yearly filing. Companies are legally required to file their accounts each year, so failing to do so is an observable sign of distress.

**Variable importance.** Permutation importance measures the loss of AUC when one variable is randomly shuffled in the test sample (Breiman 2001). The top variables are months since the latest accounts (0.063), the liquidity ratio (0.047), the sector (0.019), debt over equity (0.016), equity over total assets (0.016), working capital in days (0.014), age (0.014) and the net-loss flag (0.012).

**Projection.** At 1 January 2026, 948,562 companies are scored. The recalibrated mean probability is 1.48%, about 14,000 expected insolvencies over 2026, and the riskiest decile carries 51% of them. Among the 10,107 companies with sales of at least EUR 50 million, 0.5% had entered proceedings by late November 2026. Among the 200 that the model ranked riskiest, 6% had, about twelve times more. The list of named companies is kept off the public repository.

**Why boosting wins here.** In the mortgage study of this repository (study 02), the logistic regression held up better on later years than boosting. Here the opposite holds, which is consistent with strong interactions between ratios and with a training design that does not require extrapolating a macro variable.

---

## 5. Sector-level macro model

### 5.1 Why a second model

The firm-level model is trained on two dates. It cannot learn how the overall level of risk responds to interest rates or demand, because these variables take only two values in its training data. Adding the sector's recent insolvency rate to the firm model improves the level (calibration ratio from 0.94 to 0.98) but not the ranking, exactly the pattern described by Jacobson, Lindé and Roszbach (2013). A model with many periods is needed to estimate macro effects.

### 5.2 Population and counts

The unit is a sector $s$ (12 NAF sections plus a pooled "other" group, 13 in total) and a month $t$, from January 2018 to October 2026. Estimation starts in July 2018 so that the first months, whose follow-up judgments cannot be told apart from new failures, are left out.

- $N_{st}$: companies of sector $s$ with accounts closed in $(t-54, t-6]$ months and not recorded as ceased before $t$. This is the **same population definition as the firm score**, applied every month.
- $Y_{st}$: companies of that population whose proceedings open in month $t$. A judgment counts as a new failure if no other opening was published for the same SIREN in the previous 365 days.

The fixed population definition matters. A first version counted every company ever seen in the accounts file. Because the file starts in 2016, a company that failed in 2018 had less time to appear in it than one that failed in 2024. That version overstated the rise in failures since 2018: the annual rate went from 0.7% to 1.4% instead of 1.0% to 1.4%.

Annual insolvency rates in this population: 0.95% (2018), 1.05% (2019), 0.73% (2020), 0.63% (2021), 0.96% (2022), 1.28% (2023), 1.42% (2024), 1.38% (2025), 1.38% (2026, January to October, annualised).

### 5.3 Model

$Y_{st}$ is modelled as a Poisson count whose mean is proportional to the population at risk:

$$
\mathbb{E}\left[Y_{st} \mid N_{st}, z_t\right] = N_{st} \exp\Big( \alpha_s + \gamma_{m(t)} + \delta S_t + (1-S_t)\big( \beta' z_t + \textstyle\sum_{k} \theta_k\, z_{k t}\, \mathbf{1}\lbrace s \in G_k \rbrace \big) \Big),
$$

where

- $\ln N_{st}$ is an offset (coefficient fixed at 1), so that $\exp(\cdot)$ is a monthly insolvency rate;
- $\alpha_s$ are sector effects (average level of risk by sector);
- $\gamma_{m(t)}$ are calendar-month effects. Courts slow down in August, when openings drop by about two thirds;
- $S_t = 1$ from March 2020 to December 2021, the period of State support (PGE loans, deferrals, solidarity fund). During it the usual link between the economy and failures was suspended. It gets its own level $\delta$, and the macro drivers are switched off;
- $z_t$ is the vector of macro drivers;
- $\theta_k$ are extra sensitivities for sectors that theory says are more exposed: energy prices for manufacturing and hotels-restaurants (energy-intensive), interest rates for construction and real estate (debt-financed).

With this log-linear form, a change $\Delta$ in driver $k$ multiplies expected insolvencies by $\exp(\beta_k \Delta)$, so $100(e^{\beta_k \Delta} - 1)$ is a percentage effect.

### 5.4 Drivers

All drivers are built so that only information available at the start of month $t$ is used, with publication lags of three to six months. $\mathrm{MA}_k$ denotes a trailing $k$-month average.

| Driver | Definition | Source | Rationale |
|---|---|---|---|
| Business climate gap | $(100 - \mathrm{MA}_6(\text{climate})_{t-3}) / 10$ | INSEE | demand faced by firms; 1 unit = one standard deviation of the indicator |
| Interest rate level | $\mathrm{MA}_{12}(\text{Euribor 3m})_{t-6}$, in points | OECD via FRED | cost of new and floating-rate debt; firms refinance gradually (Duffie, Saita and Wang 2007) |
| Energy price level | $\ln \mathrm{MA}_{12}(\text{EU gas price})_{t-6}$ | IMF via FRED | input cost shock of 2021-2022 (Banque de France 2023) |
| Unemployment change | $u_{t-3} - u_{t-15}$, in points | OECD via FRED | household demand, business cycle (Bonfim 2009) |

Candidates tested and not retained: the change in Euribor over 12 months, the change in gas prices over 12 months, the France-Germany 10-year sovereign spread (a measure of country risk, relevant after the 2024 political crisis) and the VIX (market stress, a proxy for the financial-conditions channel of Gilchrist and Zakrajšek 2012).

### 5.5 Estimation and inference

The coefficients are estimated by Poisson quasi-maximum likelihood. The estimator is consistent as long as the mean is correctly specified, even if the counts are not Poisson distributed, for example overdispersed (Gourieroux, Monfort and Trognon 1984). The Pearson statistic divided by the degrees of freedom is 1.79, so the variance is about 1.8 times the mean, which the robust variance below accounts for.

All sectors share the same value of $z_t$ in a given month, and common shocks hit them together (the frailty of Duffie et al. 2009). Errors are therefore correlated within a month. The variance is estimated with the cluster-robust sandwich formula, clustering by month (Cameron and Miller 2015):

$$
\widehat{V}(\hat\beta) = \Big(\sum_{st} \hat\mu_{st} X_{st} X_{st}'\Big)^{-1} \Big( \sum_{t} \hat u_t \hat u_t' \Big) \Big(\sum_{st} \hat\mu_{st} X_{st} X_{st}'\Big)^{-1}, \qquad \hat u_t = \sum_{s} X_{st}\,(Y_{st} - \hat\mu_{st}),
$$

with $\hat\mu_{st}$ the fitted mean and $X_{st}$ the regressors.

**Identification.** The macro coefficients are identified from time variation: 100 months that include one rate cycle (Euribor from -0.5% to 4% and back to 2%), one energy shock and the COVID period. They describe how insolvencies co-moved with these drivers in 2018-2026; they are not causal effects in a strict sense. In particular, the catch-up of failures postponed during COVID coincided with the rate increases of 2022-2023, and part of it may be attributed to rates.

### 5.6 Results

**Coefficients** (full sample, July 2018 - October 2026, 13 sectors × 100 months):

| Driver | Coefficient | Clustered s.e. | p-value | Effect of the shock | 90% interval |
|---|---|---|---|---|---|
| Business climate gap (10 points) | 0.144 | 0.038 | <0.001 | +15.5% | +8.5% to +23.0% |
| Euribor level (1 point) | 0.036 | 0.009 | <0.001 | +3.6% | +2.0% to +5.2% |
| Log gas price level (+50%) | 0.053 | 0.015 | <0.001 | +2.2% | +1.2% to +3.2% |
| Unemployment change (1 point) | 0.064 | 0.031 | 0.037 | +6.6% | +1.4% to +12.1% |
| Extra, gas × manufacturing | 0.027 | 0.014 | 0.060 | | |
| Extra, gas × hotels-restaurants | 0.074 | 0.015 | <0.001 | | |
| Extra, rate × construction | -0.013 | 0.006 | 0.032 | | |
| Extra, rate × real estate | 0.081 | 0.016 | <0.001 | | |
| Support period (level) | -0.493 | 0.052 | <0.001 | -38.9% | |

All drivers have the expected sign. Combining main and extra effects, one point of Euribor raises insolvencies by about 12% in real estate ($e^{0.036+0.081}-1$) and about 2% in construction. Gas prices 50% higher raise them by about 5% in hotels and restaurants ($e^{(0.053+0.074)\ln 1.5}-1$). During the support period, insolvencies were 39% below what sector and season alone would predict.

![Effect of an adverse move in each driver](results/v3_macro_effects.png)

**Out-of-time test.** The model is estimated on July 2018 - December 2023 and used to predict January 2024 - October 2026 with the observed drivers:

| Model | 2024 | 2025 | 2026 (Jan-Oct) | Mean absolute error by sector |
|---|---|---|---|---|
| Sector, season and support period only | -24.8% | -23.5% | -25.7% | 25% to 28% |
| Persistence: each sector's rate over the last 12 months | -10.7% | -9.2% | -11.9% | 12% to 14% |
| **With macro drivers** | **-1.9%** | **+1.9%** | **+10.7%** | 15% to 18% |

Errors are predicted divided by observed totals, minus one. The macro model tracks the rise and the 2024-2025 plateau far better than the alternatives. In 2026 it expects a further increase that did not happen: unemployment rose and gas prices jumped in March 2026, but insolvencies eased. Sector by sector, persistence is slightly more accurate. The macro model explains the total better than the split between sectors.

![Insolvencies over 12 months: observed, fitted and scenarios](results/v3_insolvencies_and_scenarios.png)

**Specification search.** Six sets of drivers were compared on the test years:

| Specification | 2024 | 2025 | 2026 | Wrong sign or p > 0.10 (full sample) |
|---|---|---|---|---|
| A. rate change, spread, gas change, VIX, climate | -8.2% | -16.2% | -21.0% | gas change, VIX |
| B. rate level, spread, gas change, VIX, climate | +21.6% | +32.2% | +9.0% | climate, spread, gas change, VIX |
| C. climate, rate level | +10.9% | +22.6% | +11.1% | none |
| D. climate, rate level, spread | +11.0% | +24.1% | +12.5% | spread |
| E. climate, rate level, gas level | +5.7% | +14.6% | +4.8% | none |
| **F. climate, rate level, gas level, unemployment (retained)** | **-1.9%** | **+1.9%** | **+10.7%** | **none** |

F is retained because every driver has the expected sign and a clear effect, and because it has the smallest errors on 2024 and 2025. Choosing among six specifications on the test years makes the reported test errors somewhat optimistic. E, simpler, does better on 2026. Publishing the full table lets the reader judge.

---

## 6. Stress scenarios for 2027

### 6.1 Scenario design

Each scenario sets an end value $v^{\ast}$ for the business climate, Euribor, gas price and unemployment. Each series moves linearly from its October 2026 value $v_0$ to $v^{\ast}$ between November 2026 and April 2027, then stays there until December 2027:

$$
v_t = v_0 + w_t\,(v^{\ast} - v_0), \qquad w_t = \min\left(1,\ \frac{t - \text{Nov 2026}}{\text{Apr 2027} - \text{Nov 2026}}\right).
$$

| Scenario | Business climate | Euribor 3m | Gas price | Unemployment | Reference |
|---|---|---|---|---|---|
| Baseline | latest value | latest value | latest value | latest value | |
| Adverse | 88 | +1.5 points | × 2 | +1 point | 2012-2013 trough, rates and energy back towards 2023 |
| Severe | 78 | +2.5 points | × 3 | +2 points | 2009 demand, 2023 rate peak and beyond, late-2022 energy |

The drivers are then rebuilt with their lags and averages, and the population at risk is held at its October 2026 level.

### 6.2 Parameter uncertainty

To reflect the uncertainty on the estimated effects, 300 coefficient vectors are drawn from $\mathcal N(\hat\beta, \widehat V)$, where $\widehat V$ is the clustered variance. Each draw gives a prediction for 2027, and the 5th and 95th percentiles form a 90% interval. These intervals do not cover uncertainty about the scenarios themselves or about the model's form.

### 6.3 Results

| Scenario | Insolvencies in 2027 | 90% interval | vs baseline |
|---|---|---|---|
| Baseline | 12,894 | 12,429 to 13,374 | |
| Adverse | 14,134 | 13,513 to 14,890 | +9.6% |
| Severe | 16,054 | 14,805 to 17,526 | +24.5% |

In the baseline, the annual rate stays around 1.4%, as in 2024-2026, against 1.0% in 2018-2019. Baseline rates are highest in construction (2.5%), hotels and restaurants (2.2%) and transport (2.1%). Multipliers in the severe scenario range from 1.24 (construction) to 1.25 (manufacturing), 1.27 (hotels-restaurants) and 1.28 (real estate).

### 6.4 From sector scenarios to firm-level probabilities

Let $m_s$ be the ratio of scenario to baseline insolvencies in sector $s$. The stressed probability of firm $i$ in sector $s$ applies $m_s$ to its odds:

$$
\frac{p_i^{\text{stress}}}{1 - p_i^{\text{stress}}} = m_s \cdot \frac{p_i}{1-p_i} \quad\Longleftrightarrow\quad p_i^{\text{stress}} = \sigma\big(\operatorname{logit}(p_i) + \ln m_s\big).
$$

For small probabilities this is close to $p_i^{\text{stress}} \approx m_s\, p_i$. It keeps the firm ranking and moves the level by sector, the same operation as the recalibration of Section 4.5. In the study, it is applied privately to a watch list of large companies.

---

## 7. Robustness, checks and limits

**Checks performed.**

- Yearly BODACC counts compared with official statistics (Section 3.2).
- No look-ahead: SIRENE fields updated after failures are excluded, firm covariates use accounts closed at least 6 months before the scoring date, and macro drivers are lagged 3 to 6 months.
- Validation on years never used for estimation, for both layers, and comparison with simple benchmarks.
- Fixed population definition across months (Section 5.2), after detecting the bias of the first version.
- Full specification search published (Section 5.6).

**Limits.**

1. **Coverage.** Only companies with published accounts are covered: about one failing company in five for the recent-accounts population. Very small firms and those filing confidentially are under-represented.
2. **Filing dates.** The open accounts file does not record when accounts were filed. At past scoring dates, accounts filed late already appear, so the filing-delay signal is measured with error. It is probably understated at past dates and slightly overstated at the projection date.
3. **Current register values.** Sector and legal form come from the current SIRENE file, not as of the scoring date.
4. **One cycle.** The macro effects rest on one rate cycle, one energy shock and the COVID break. A shock of a different nature, such as a banking crisis or a sovereign crisis, could propagate differently.
5. **Omitted catch-up dynamics.** No variable captures the repayment of State-guaranteed loans or the backlog of postponed failures. This probably explains the overestimate of 2026, and means that part of the 2022-2024 rise may be wrongly attributed to rates and energy.
6. **Homogeneous macro effects across firm sizes.** Small firms are likely more sensitive to rates and demand than large ones.
7. **Scenario intervals** reflect parameter uncertainty only.

**Possible extensions.** Firm-size interactions; a variable for PGE repayment schedules; a regional breakdown using establishment-level SIRENE data; Bank Lending Survey indicators on credit standards; and a combined forecast that uses the macro model for the total and persistence for the sector split.

---

## 8. Conclusion

Open data are enough to build a credible two-layer model of corporate insolvency risk in France. At the firm level, financial ratios and, above all, filing behaviour rank companies well on years the model never saw: the riskiest tenth of firms accounts for half of subsequent failures. At the aggregate level, business climate, interest rates, energy prices and unemployment explain most of the doubling of insolvencies since 2021, with sector sensitivities that match economic intuition. Under a severe but plausible 2027 scenario, insolvencies would be about a quarter above the baseline.

For a lender, the practical implications are threefold. Monitor clients that stop filing accounts, whatever their score. Plan for a level of failures that stays well above pre-COVID. And size provisions or capital against sector-specific stress, with real estate, hotels and restaurants and manufacturing the most exposed.

---

## References

- Altman, E. I. (1968). Financial ratios, discriminant analysis and the prediction of corporate bankruptcy. *Journal of Finance*, 23(4), 589-609.
- Banque de France (2023). Analyses of the energy price shock and of lending rates to SMEs. *Bulletin de la Banque de France* and *Stat Info* publications.
- Bonfim, D. (2009). Credit risk drivers: Evaluating the contribution of firm level information and of macroeconomic dynamics. *Journal of Banking & Finance*, 33(2), 281-299.
- Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5-32.
- Cameron, A. C., and Miller, D. L. (2015). A practitioner's guide to cluster-robust inference. *Journal of Human Resources*, 50(2), 317-372.
- Carling, K., Jacobson, T., Lindé, J., and Roszbach, K. (2007). Corporate credit risk modeling and the macroeconomy. *Journal of Banking & Finance*, 31(3), 845-868.
- Das, S. R., Duffie, D., Kapadia, N., and Saita, L. (2007). Common failings: How corporate defaults are correlated. *Journal of Finance*, 62(1), 93-117.
- Duffie, D., Eckner, A., Horel, G., and Saita, L. (2009). Frailty correlated default. *Journal of Finance*, 64(5), 2089-2123.
- Duffie, D., Saita, L., and Wang, K. (2007). Multi-period corporate default prediction with stochastic covariates. *Journal of Financial Economics*, 83(3), 635-665.
- European Banking Authority (2017). Guidelines on PD estimation, LGD estimation and the treatment of defaulted exposures (EBA/GL/2017/16).
- Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *Annals of Statistics*, 29(5), 1189-1232.
- Gilchrist, S., and Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review*, 102(4), 1692-1720.
- Gourieroux, C., Monfort, A., and Trognon, A. (1984). Pseudo maximum likelihood methods: Applications to Poisson models. *Econometrica*, 52(3), 701-720.
- Hanley, J. A., and McNeil, B. J. (1982). The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology*, 143(1), 29-36.
- Jacobson, T., Lindé, J., and Roszbach, K. (2013). Firm default and aggregate fluctuations. *Journal of the European Economic Association*, 11(4), 945-972.
- Ohlson, J. A. (1980). Financial ratios and the probabilistic prediction of bankruptcy. *Journal of Accounting Research*, 18(1), 109-131.
- Rajan, U., Seru, A., and Vig, V. (2015). The failure of models that predict failure: Distance, incentives, and defaults. *Journal of Financial Economics*, 115(2), 237-260.
- Regulation (EU) No 575/2013 (Capital Requirements Regulation), article 178: default of an obligor.
- Shumway, T. (2001). Forecasting bankruptcy more accurately: A simple hazard model. *Journal of Business*, 74(1), 101-124.

---

## Appendix A. Reproduction

All code is in [`src/`](src/); company-level data are not redistributed.

```bash
uv run python studies/03_french_firms/src/download.py ratios
uv run python studies/03_french_firms/src/download.py sirene
uv run python studies/03_french_firms/src/bodacc_dila.py download --years 2018-2026
uv run python studies/03_french_firms/src/parse_bodacc.py
uv run python studies/03_french_firms/src/prepare.py
uv run python studies/03_french_firms/src/build_scoring.py      # firm panel on fixed dates
uv run python studies/03_french_firms/src/model_scoring.py      # firm-level model (Section 4)
uv run python studies/03_french_firms/src/macro_download.py     # macro series
uv run python studies/03_french_firms/src/sector_month.py       # sector model and scenarios (Sections 5-6)
```

Result tables: `results/v2_*.csv` (firm level) and `results/v3_*.csv` (sector level and scenarios).

## Appendix B. Use of AI

Code and text were drafted with an AI assistant (Claude) and checked by running every step on the real data, by comparison with official statistics and by out-of-time tests. The issues found and how they were fixed are listed in [ai_log.md](ai_log.md); among them, the population bias described in Section 5.2.
