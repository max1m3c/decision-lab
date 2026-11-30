# Study 01: did markets reprice industries when generative AI arrived?

English | [Français](README.fr.md) · [One-page memo](memo.md) · [Working paper](paper.md) · [Glossary](../../GLOSSARY.md)

## In short

I measured how 49 US industries moved on the stock market after three generative-AI events in 2022 and 2023. Once the usual drivers of stock returns are taken out, no industry group moved more than chance would produce, including a basket of tech industries chosen in advance. Published research that works company by company does find an effect, which suggests the market priced AI inside industries rather than across them.

## Why this question

An asset manager, a bank's coverage team or a strategy consultant may be asked: "Is generative AI a threat or an opportunity for the sectors we invest in?" If the market had already repriced whole sectors, betting on AI by over- or under-weighting industries would come too late. If it had not, the opportunity could still be there. The study tests which of the two happened.

## The three events

| Event | Date (day 0) | Why it matters |
|---|---|---|
| ChatGPT is released | 30 Nov 2022 | A surprise, with no revenue attached yet |
| GPT-4 is released | 14 Mar 2023 | The capabilities become concrete |
| Nvidia publishes its results | 25 May 2023 (first trading day after the 24 May release) | The first large, dated revenue forecast linked to AI |

## Data

The Kenneth French Data Library (Dartmouth) publishes free daily returns for 49 US industry portfolios, built from all stocks listed on the main US exchanges and weighted by company size, together with the five Fama-French factors. The code downloads them directly.

## Approach

**What "abnormal" means.** On any given day, an industry moves partly because the whole market moves, and partly because of its size, its value or growth style, its profitability and its investment. A standard model (the Fama-French five-factor model) captures these common drivers. I estimated it on about one year of trading before ChatGPT (from 250 to 30 trading days before 30 November 2022) and used it to predict what each industry should have done after each event. The difference between what happened and what the model expected is the abnormal return. Adding it up over 5, 20 or 60 trading days gives the cumulative abnormal return (CAR).

**How to tell a real effect from noise.** Industry returns move a lot even on quiet days. To measure how big a "normal" CAR is, I ran the same calculation on 200 dates drawn at random between June 2020 and June 2022. If the real event gives a CAR no bigger than most of these placebo dates, it is not evidence of anything. I also counted how many of the 49 industries look "significant": at the 5% level, about 2.5 should by chance alone.

**A tech basket fixed in advance.** To avoid picking the industries that happen to look good after the fact, I defined one basket before looking at results: chips and electronic equipment, software, computer hardware and business services (which includes IT and internet services), equally weighted.

The code was first checked on simulated data with a known +8% shock: over 300 simulations, it recovered 8.0% on average.

## Results

| Event | Tech basket, 20-day CAR | Placebo p-value | Industries significant at 5% (2.5 expected by chance) |
|---|---|---|---|
| ChatGPT | -0.6% | 0.64 | 1 |
| GPT-4 | -0.4% | 0.73 | 0 |
| Nvidia results | +0.7% | 0.61 | 2 |

![Tech basket abnormal returns with 95% confidence intervals](results/tech_basket_ci.png)

Every confidence interval crosses zero. The only short-term signal comes after Nvidia's results: the tech basket gains 1.4% in five days (not significant at 5%), and the electronic equipment industry gains 4.6% (t-statistic 2.6), but Nvidia is itself part of that industry, so part of the move is mechanical.

After Nvidia's results, several cyclical industries (machinery, fabricated products, construction materials) also rose. Two readings are possible: investors buying the "picks and shovels" of AI (data centres, power, equipment), or the US debt-ceiling deal reached at the same time. The data in this study cannot separate them.

The power of the test has a limit: given how much the tech basket moves on ordinary days, the study could only detect a move of about 4% or more over 20 days.

## How this fits with published research

Eisfeldt, Schubert and Zhang (2023) measure each company's exposure to generative AI from the jobs of its employees. They find that a portfolio buying the most exposed companies and selling the least exposed earned about 5% in the two weeks after ChatGPT's release. Their exposure varies within industries, so grouping companies by industry averages it out. The two results fit together: the market did react, company by company, not industry by industry.

## Limits

- US stocks only.
- Industry portfolios are weighted by company size, so a few giants dominate some of them (one carmaker drives the autos portfolio).
- Other news fell inside the windows: US inflation figures and a Fed meeting on 13 and 14 December 2022, the debt-ceiling deal in late May and early June 2023.
- The model's sensitivities were estimated in 2022 and may have changed by mid-2023.

## Next step

Link each industry's reaction to a published AI-exposure score (for example Felten, Raj and Seamans, or Eloundou et al. 2023), mapped to the 49 industries. The code already runs this test if a file `exposure.csv` (`industry,exposure`) is provided; the scores must come from a published source, not be assigned by hand.

## References
- MacKinlay, A. C. (1997). Event Studies in Economics and Finance. *Journal of Economic Literature*, 35(1).
- Fama, E. F. & French, K. R. (2015). A five-factor asset pricing model. *Journal of Financial Economics*, 116(1).
- Eisfeldt, A. L., Schubert, G. & Zhang, M. B. (2023). Generative AI and Firm Values. NBER Working Paper 31222.
- Harvey, C. R., Liu, Y. & Zhu, H. (2016). ...and the Cross-Section of Expected Returns. *Review of Financial Studies*, 29(1).

## Files

| File | Content |
|---|---|
| `src/data.py` | Downloads and reads the Kenneth French files |
| `src/event_study.py` | Abnormal returns, CAR, placebo test |
| `src/run.py` | Runs the three events, the tech basket and the checks |
| `results/car_0_20_by_event.csv` | 20-day CAR for each industry and event |
| `results/car_by_industry_<event>.csv` | Detail per event, with t-statistics and placebo p-values |
| `results/tech_basket.csv`, `multiple_testing.csv` | Tech basket and chance check |
| `results/*.png` | Charts |
| `memo.md`, `ai_log.md` | Decision memo, AI log |

## Reproduce

```bash
uv run python studies/01_genai_repricing/src/run.py              # downloads public data, writes results/
uv run python studies/01_genai_repricing/src/run.py --synthetic  # check on simulated data with a known shock
```
