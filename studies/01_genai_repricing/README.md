# Study 01 — Did markets reprice industries after ChatGPT's release?

## 1. The vague question
> *"Is generative AI a threat or an opportunity for the sectors our clients are exposed to?"*
> (typical question from an asset manager, a corporate & investment bank coverage team, or a strategy consultancy)

## 2. Restated decision
Should sector allocations / client advisory treat GenAI exposure as a priced risk factor **already reflected in valuations**, or as a source of mispricing still to be exploited?
→ We measure whether, and how much, the market repriced each industry right after a sharp, unexpected public shock: the release of ChatGPT on **30 November 2022**.

## 3. KPIs
- Primary: cumulative abnormal return (CAR) per industry over 20 trading days after the event.
- Secondary: CAR over [0,5] and [0,60]; placebo p-value.

## 4. Identification
- **Normal returns**: Fama-French 5-factor model estimated over trading days [−250, −30].
- **Key assumption**: no other industry-specific shock in the event window that would line up with AI exposure.
- **Known confounders in the window**: US CPI release (13 Dec 2022) and FOMC meeting (14 Dec 2022). These are market-wide; the factor model absorbs most of them, and the placebo test measures how large "normal" CARs are.
- **Placebo inference**: the same CAR is computed on 200 random pseudo-event dates (Jun 2020 – Jun 2022). The p-value is the share of placebo CARs at least as large in absolute value.

## 4b. Three events (added)
| Event | Day 0 | Why |
|---|---|---|
| `chatgpt` | 30 Nov 2022 | Public release of ChatGPT: a surprise, but no revenue attached yet |
| `gpt4` | 14 Mar 2023 | Release of GPT-4: capabilities made concrete |
| `nvidia` | 25 May 2023 | First trading day after Nvidia's Q1 FY24 results (24 May, after close): first large, dated AI revenue guidance |

- All normal-return models are estimated on the **same pre-ChatGPT window** ([−250, −30] days before 30 Nov 2022), so that one event's reaction does not contaminate the model used for the next one.
- Caveats: the further an event is from the estimation window, the more betas may have drifted; the GPT-4 [0,60] window overlaps the Nvidia event; Nvidia itself sits in the `Chips` portfolio, so part of the `Chips` reaction is mechanical.

## 5. Data
- Kenneth French Data Library: 49 industry portfolios (daily, value-weighted), Fama-French 5 factors (daily). Public and free; downloaded by `src/data.py`.
- US-listed firms only, which limits external validity for European portfolios.

## 6. Step 2 (cross-section)
Test whether CARs line up with a **published** AI-exposure measure (e.g. Felten, Raj & Seamans' AI Occupational Exposure; Eloundou et al. 2023 "GPTs are GPTs").
Map it to the 49 industries with a documented crosswalk and save it as `exposure.csv` (`industry,exposure`); `run.py` then estimates
CAR_i = a + b · Exposure_i with HC3 robust standard errors.
Do not hand-score industries: the exposure measure must come from an external, citable source.

## 7. Outputs
- `results/car_by_industry_<event>.csv` — CARs, t-stats, placebo p-values, one file per event
- `results/car_long.csv` — all events stacked (one row per industry × event), for panel regressions
- `results/car_0_20_by_event.csv` — 20-day CAR side by side for the 3 events + average
- `results/car_top_bottom_<event>.png` — top/bottom 10 industries per event
- `results/cross_section.txt` — step 2 regression (if `exposure.csv` exists)
- `memo.md` — 1-page decision memo (to write from `templates/decision_memo.md`)
- `ai_log.md` — what AI produced and what was checked

## References
- MacKinlay, A. C. (1997). Event Studies in Economics and Finance. *Journal of Economic Literature*, 35(1).
- Fama, E. F. & French, K. R. (2015). A five-factor asset pricing model. *Journal of Financial Economics*, 116(1).
- Eisfeldt, A. L., Schubert, G. & Zhang, M. B. (2023). Generative AI and Firm Values. NBER Working Paper 31222.
- Harvey, C. R., Liu, Y. & Zhu, H. (2016). ...and the Cross-Section of Expected Returns. *Review of Financial Studies*, 29(1).
