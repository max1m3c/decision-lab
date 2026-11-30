# Did markets reprice industries when generative AI arrived? An event study of 49 US industries around ChatGPT, GPT-4 and Nvidia's 2023 results

**Maxime Cambione**, Université Grenoble Alpes (MIASHS, Business & Data Analytics) · Working paper, November 2026

English | [Français](paper.fr.md) · [Study README](README.md) · [Decision memo](memo.md) · [Code](src/)

---

## Abstract

This paper asks whether the US stock market repriced whole industries when generative AI became public. I run a standard event study on the 49 Fama-French industry portfolios around three dated events: the release of ChatGPT (30 November 2022), the release of GPT-4 (14 March 2023) and Nvidia's first quarterly results with a large AI-driven forecast (24 May 2023, after the close). Normal returns come from the Fama-French five-factor model estimated on a common pre-event window. Inference relies on parametric t-statistics, on an empirical null distribution built from 200 placebo dates, and on a binomial count of significant industries. No industry group moved more than chance would produce. An equally weighted basket of four technology industries, fixed in advance, shows 20-day cumulative abnormal returns of -0.6%, -0.4% and +0.7% (placebo p-values 0.64, 0.73, 0.61). The number of industries significant at 5% (1, 0 and 2) is at or below the 2.5 expected by chance. The test can detect moves of about 4% over 20 days. Firm-level research finds a significant reaction to ChatGPT (Eisfeldt, Schubert and Zhang 2023); read together, the results suggest that the market priced generative AI within industries rather than across them.

**Keywords:** event study, abnormal returns, Fama-French five-factor model, placebo test, multiple testing, generative AI, industry portfolios.
**JEL codes:** G12, G14, O33.

---

## 1. Introduction

Asset managers, bank coverage teams and strategy consultants are routinely asked whether generative AI is a threat or an opportunity for the sectors they follow. A preliminary question is what the market has already priced. If whole industries were repriced when the technology became public, sector bets on AI would come too late. If not, either the market sees AI as a firm-specific matter, or it has not yet formed a view.

Event studies answer this kind of question. They compare returns around a dated piece of news with what a model of normal returns predicts (MacKinlay 1997). Generative AI offers three clear dates: the public release of ChatGPT, a surprise with no revenue attached; GPT-4, which made the capabilities concrete; and Nvidia's May 2023 results, the first large, dated revenue forecast linked to AI.

The paper makes three choices to avoid false discoveries, a known problem when many portfolios and windows are tested (Harvey, Liu and Zhu 2016). First, one technology basket is defined before looking at results and tested as a single hypothesis. Second, significance is judged against an empirical distribution of placebo events, not only against parametric t-statistics. Third, the number of significant industries is compared with what chance would produce.

Section 2 reviews the literature, Section 3 describes the data, Section 4 the method, Section 5 the results, Section 6 discusses them and Section 7 concludes.

---

## 2. Related literature

**Event-study methodology.** MacKinlay (1997) and Campbell, Lo and MacKinlay (1997) set out the standard design: estimate a normal-return model on a window before the event, compute abnormal returns over an event window, and cumulate them. Brown and Warner (1985) show that daily-return event studies are well specified with simple market models, but that power falls quickly as the event window lengthens. When all units share the same event date, abnormal returns are correlated across units and standard tests over-reject (Kolari and Pynnönen 2010). This matters here, since the 49 industries share each event date.

**Factor models.** Fama and French (1993) add size and value factors to the market; Fama and French (2015) add profitability (RMW) and investment (CMA). The five-factor model is a common benchmark for industry and portfolio returns.

**Multiple testing.** Harvey, Liu and Zhu (2016) argue that, with hundreds of tested factors, the usual 5% threshold produces many false discoveries. The same logic applies to 49 industries × 3 events × 3 windows.

**Generative AI and asset prices.** Eisfeldt, Schubert and Zhang (2023) build a firm-level exposure to generative AI from the tasks of each firm's workforce. A portfolio long the most exposed firms and short the least exposed earned about 5% in the two weeks after ChatGPT's release. Occupational exposure measures include Felten, Raj and Seamans (2021) and Eloundou, Manning, Mishkin and Rock (2024). These measures vary strongly within industries.

---

## 3. Data

The Kenneth French Data Library publishes daily returns of 49 value-weighted US industry portfolios, built from all NYSE, AMEX and NASDAQ common stocks, and the daily five factors: market excess return (Mkt-RF), size (SMB), value (HML), profitability (RMW), investment (CMA) and the risk-free rate (RF). The sample runs from January 2019 to the end of 2023.

**Events.** Day 0 is the first trading day on or after the event date.

| Event | Day 0 | Nature of the news |
|---|---|---|
| ChatGPT released | 30 Nov 2022 | surprise; capabilities shown, no revenue |
| GPT-4 released | 14 Mar 2023 | concrete capabilities, API and enterprise use |
| Nvidia Q1 FY2024 results | 25 May 2023 | first large AI-driven revenue forecast (released 24 May after the close) |

**Technology basket (fixed in advance).** An equally weighted portfolio of four industries: semiconductors and electronic equipment (Chips), computer software (Softw), computer hardware (Hardw) and business services (BusSv, which includes IT and internet services).

---

## 4. Method

### 4.1 Normal returns

For each industry $i$, the normal excess return is modelled with the five-factor model

$$
R_{it} - R_{ft} = \alpha_i + \beta_i^{M}(R_{Mt}-R_{ft}) + \beta_i^{S}\,SMB_t + \beta_i^{H}\,HML_t + \beta_i^{R}\,RMW_t + \beta_i^{C}\,CMA_t + \varepsilon_{it},
$$

estimated by OLS on trading days $[-250, -30]$ before ChatGPT's release. The same estimation window is used for the three events, so that the reaction to one event does not contaminate the normal-return model of the next (GPT-4 comes only 70 trading days after ChatGPT).

### 4.2 Abnormal and cumulative abnormal returns

The abnormal return on event day $\tau$ is the realised excess return minus the factor-predicted excess return. The intercept $\hat\alpha_i$ is excluded, so that a pre-event trend is not extrapolated:

$$
AR_{i\tau} = (R_{i\tau} - R_{f\tau}) - \hat\beta_i' F_\tau, \qquad CAR_i(\tau_1, \tau_2) = \sum_{\tau=\tau_1}^{\tau_2} AR_{i\tau}.
$$

Three windows are reported: $[0, 5]$, $[0, 20]$ and $[0, 60]$ trading days. The main window is $[0, 20]$, about one month.

### 4.3 Parametric test

Under the null of no abnormal return, with residual standard deviation $\hat\sigma_i$ from the estimation window and $L = \tau_2 - \tau_1 + 1$ days,

$$
t_i = \frac{CAR_i(\tau_1,\tau_2)}{\hat\sigma_i \sqrt{L}} .
$$

This statistic ignores the estimation error in $\hat\beta_i$, which is small with 220 estimation days. It also assumes that abnormal returns are independent over time and that their variance does not change around the event. The placebo test below does not rely on these assumptions.

### 4.4 Placebo test

To measure how large a CAR is on ordinary days, the whole procedure is repeated on $B = 200$ pseudo-event dates $d_b$ drawn at random among trading days from June 2020 to June 2022, each with its own estimation window $[-250, -30]$. For industry $i$, the two-sided empirical p-value is

$$
p_i = \frac{1 + \sum_{b=1}^{B} \mathbf{1}\left\lbrace |CAR_i^{(b)}| \ge |CAR_i| \right\rbrace}{1 + B}.
$$

This test automatically accounts for fat tails, volatility clustering and the typical size of 20-day moves of each industry.

### 4.5 Counting significant industries

If no industry reacted, the number $K$ of industries with $p_i < \alpha$ among $n = 49$ would follow approximately a binomial distribution:

$$
K \sim \mathrm{Binomial}(n, \alpha), \qquad \mathbb{E}[K] = n\alpha = 2.45 \text{ at } \alpha = 5\%.
$$

The one-sided p-value $\Pr(K \ge k_{\text{obs}})$ tests whether there are more significant industries than chance would produce. Industries are correlated, so the true distribution of $K$ is wider than the binomial; the test is therefore, if anything, too quick to find an effect, which reinforces a null result.

### 4.6 Power

With the technology basket's residual standard deviation, the standard error of a 21-day CAR is $\hat\sigma\sqrt{21} \approx 1.43\%$. At a 5% two-sided level and 80% power, the minimum detectable effect is

$$
\text{MDE} \approx (z_{0.975} + z_{0.80})\,\hat\sigma\sqrt{L} = (1.96 + 0.84) \times 1.43\% \approx 4.0\% .
$$

### 4.7 Validation of the code

The pipeline was run on 300 simulated datasets with a known abnormal return of +8% spread over 21 days on one portfolio. The mean estimated CAR was 8.0%.

---

## 5. Results

### 5.1 Technology basket

| Event | CAR [0,5] | t | CAR [0,20] | t | Placebo p [0,20] | CAR [0,60] | t |
|---|---|---|---|---|---|---|---|
| ChatGPT | -0.45% | -0.59 | -0.57% | -0.40 | 0.64 | +1.95% | 0.80 |
| GPT-4 | +1.21% | 1.59 | -0.40% | -0.28 | 0.73 | +0.82% | 0.34 |
| Nvidia results | +1.40% | 1.83 | +0.65% | 0.45 | 0.61 | +2.43% | 1.00 |

The basket's market beta is 1.13. All 95% confidence intervals include zero.

![Tech basket abnormal returns with 95% confidence intervals](results/tech_basket_ci.png)

### 5.2 All 49 industries

| Event | Significant at 5% | Expected | Binomial p | Significant at 10% | Expected | Binomial p |
|---|---|---|---|---|---|---|
| ChatGPT | 1 | 2.5 | 0.92 | 2 | 4.9 | 0.96 |
| GPT-4 | 0 | 2.5 | 1.00 | 1 | 4.9 | 0.99 |
| Nvidia results | 2 | 2.5 | 0.71 | 6 | 4.9 | 0.37 |

For every event and threshold, the count of significant industries is close to or below what chance alone would produce.

### 5.3 The only short-term signals

- **Nvidia results, semiconductors.** The Chips portfolio has a 5-day CAR of +4.6% ($t = 2.63$), falling to +4.7% over 20 days with $t = 1.45$ and a placebo p-value of 0.09. Nvidia is itself a large component of this value-weighted portfolio, so part of the move is the company's own reaction, not a repricing of the industry.
- **Nvidia results, cyclical industries.** Fabricated products (+23% over 20 days, placebo $p = 0.03$), autos, mining and construction materials also rose. Two readings are possible: investors buying the "picks and shovels" of AI (data centres, power, equipment), or the US debt-ceiling agreement reached in the same days. With a single event date, they cannot be separated. Fabricated products is a small portfolio, so one large move is not surprising among 49 tests.

---

## 6. Discussion

**Why a null at the industry level is informative.** The test has the power to detect a repricing of about 4% in a month for the technology basket, an economically meaningful size. Its absence, across three events and three windows, means the market did not treat generative AI as a shock to whole industries.

**Reconciling with firm-level evidence.** Eisfeldt, Schubert and Zhang (2023) find about 5% over two weeks for a long-short portfolio sorted on firm exposure. Their exposure varies within industries: inside software or business services, some firms gain and others lose. Value-weighted industry portfolios average these opposite moves. Both results are consistent with a market that priced AI firm by firm.

**Limits.**

1. US stocks only.
2. Value weighting lets a few giants dominate some portfolios: one carmaker drives Autos, and Nvidia weighs heavily in Chips.
3. Confounding news fell inside the windows: US inflation data and a Fed meeting on 13-14 December 2022, the debt-ceiling deal in late May and early June 2023.
4. Factor loadings estimated in 2022 may have changed by mid-2023.
5. Cross-sectional correlation from the common event date makes parametric tests and the binomial count too liberal. This biases towards finding effects, not against.

**Extension.** Regress industry CARs on a published AI-exposure score mapped to the 49 industries,

$$
CAR_i = a + b\,\text{Exposure}_i + u_i,
$$

with heteroskedasticity-robust (HC3) standard errors. The code runs this test if a documented exposure file is provided; scores must come from a published source, not be assigned by hand.

---

## 7. Conclusion

Around the three main public events of generative AI in 2022-2023, no group of US industries, including a technology basket fixed in advance, moved more than ordinary market noise. Combined with firm-level evidence, this suggests investors repriced AI winners and losers within industries. For an asset manager, sector allocation alone would have missed the AI story; stock selection based on firm-level exposure is where the market's reaction showed up.

---

## References

- Brown, S. J., and Warner, J. B. (1985). Using daily stock returns: The case of event studies. *Journal of Financial Economics*, 14(1), 3-31.
- Campbell, J. Y., Lo, A. W., and MacKinlay, A. C. (1997). *The Econometrics of Financial Markets*. Princeton University Press, chapter 4.
- Eisfeldt, A. L., Schubert, G., and Zhang, M. B. (2023). Generative AI and firm values. NBER Working Paper 31222.
- Eloundou, T., Manning, S., Mishkin, P., and Rock, D. (2024). GPTs are GPTs: Labor market impact potential of LLMs. *Science*, 384(6702), 1306-1308.
- Fama, E. F., and French, K. R. (1993). Common risk factors in the returns on stocks and bonds. *Journal of Financial Economics*, 33(1), 3-56.
- Fama, E. F., and French, K. R. (2015). A five-factor asset pricing model. *Journal of Financial Economics*, 116(1), 1-22.
- Felten, E., Raj, M., and Seamans, R. (2021). Occupational, industry, and geographic exposure to artificial intelligence: A novel dataset and its potential uses. *Strategic Management Journal*, 42(12), 2195-2217.
- Harvey, C. R., Liu, Y., and Zhu, H. (2016). ...and the cross-section of expected returns. *Review of Financial Studies*, 29(1), 5-68.
- Kolari, J. W., and Pynnönen, S. (2010). Event study testing with cross-sectional correlation of abnormal returns. *Review of Financial Studies*, 23(11), 3996-4025.
- MacKinlay, A. C. (1997). Event studies in economics and finance. *Journal of Economic Literature*, 35(1), 13-39.

---

## Appendix A. Reproduction

```bash
uv run python studies/01_genai_repricing/src/run.py              # downloads public data, writes results/
uv run python studies/01_genai_repricing/src/run.py --synthetic  # check on simulated data with a known shock
```

Result tables are in [`results/`](results/): CARs by industry and event, technology basket, multiple-testing counts.

## Appendix B. Use of AI

Code and text were drafted with an AI assistant (Claude) and checked on simulated data with a known effect and against the published data. The checks and fixes are listed in [ai_log.md](ai_log.md).
