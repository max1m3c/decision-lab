# Decision memo — Did markets reprice industries for generative AI?

**To:** Head of sector allocation (asset manager) · **From:** Maxime Cambione · **Date:** November 2026
**Study:** [01_genai_repricing](README.md) · **Data:** Kenneth French Data Library (49 US industry portfolios, Fama-French 5 factors, daily) · 🇫🇷 [Version française](memo.fr.md)

## Recommendation
**Do not use industry-level "AI exposure" tilts as a way to capture the generative-AI theme.** Around the three key AI events of 2022-23, US industry portfolios, including a pre-specified tech basket, show no abnormal repricing beyond what chance produces. The effect, where it exists, sits at the level of a few firms, so it should be captured by stock selection rather than by sector allocation.

## Confidence: Medium
The null result at industry level passes a placebo test and a multiple-testing check. It does not rule out effects smaller than about 4% over a month, nor large firm-level effects diluted inside industry portfolios.

## Key evidence
| Event (day 0) | Tech basket* 20-day CAR | Placebo p-value | Industries significant at 5% (expected by chance: 2.5 of 49) |
|---|---|---|---|
| ChatGPT release (30 Nov 2022) | −0.6% | 0.64 | 1 |
| GPT-4 release (14 Mar 2023) | −0.4% | 0.73 | 0 |
| Nvidia Q1 FY24 results (25 May 2023) | +0.7% | 0.61 | 2 |

*Equal-weighted Chips, Software, Hardware, Business Services, fixed before looking at results.

- **Short-window signal only after Nvidia's results:** the tech basket gains +1.4% in 5 days (t = 1.8, not significant at 5%). The electronic equipment industry (which includes semiconductors) gains +4.6% (t = 2.6), but Nvidia itself belongs to that portfolio, so part of the move is mechanical.
- **No more "winners" than noise:** binomial tests of the number of significant industries give p = 0.92, 1.00 and 0.71 for the three events.
- **Abnormal returns are relative to a Fama-French 5-factor model** estimated on a common pre-ChatGPT window, so market, size, value, profitability and investment effects are removed.

## Related evidence
- **Eisfeldt, Schubert & Zhang (2023), "Generative AI and Firm Values", NBER WP 31222.** Using a firm-level measure of workforce exposure to GenAI, they find that a long-short "Artificial-Minus-Human" portfolio earned about 5% in the two weeks after ChatGPT's release, with prices adjusting over several weeks. Exposure in their measure varies *within* industries (it depends on each firm's occupations), so averaging firms into industry portfolios can cancel it out. This is consistent with our null result at industry level and supports the recommendation to work at firm level.
- **Harvey, Liu & Zhu (2016), "...and the Cross-Section of Expected Returns", Review of Financial Studies.** Testing many portfolios at once inflates false discoveries; this motivates our multiple-testing check.

## What would change my mind
- A significant positive link between industry abnormal returns and a published AI-exposure score (step 2 of the study).
- Firm-level evidence that AI-exposed firms outperformed their own industry around these events (Eisfeldt et al. 2023 report such evidence for ChatGPT; replicating it is the natural extension).

## Limits
- US-listed stocks only; value-weighted portfolios are dominated by a few large firms (e.g. a single carmaker drives the Autos portfolio).
- Confounding macro news in the windows: US CPI and FOMC (13-14 Dec 2022); US debt-ceiling deal (late May - early June 2023), which may explain the cyclical rally (machinery, fabricated products, materials) after the Nvidia event.
- Betas estimated in 2022 may have drifted by mid-2023.
- Minimum detectable effect for the tech basket ≈ 4% over 20 days (80% power, 5% two-sided), given its residual volatility.

## Next step
Build the industry-level AI-exposure score from a published source and run the cross-sectional test (step 2), so the cyclical rally after Nvidia's results can be attributed either to AI infrastructure or to macro news.
