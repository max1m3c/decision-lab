# AI log — Study 01

| Date | What the AI produced | How I checked it | Issue found / fix |
|---|---|---|---|
| 2026-11-29 | Initial pipeline (data parser, event-study functions, run script) drafted with Claude | Parser tested on a sample of the French CSV format; estimator tested on 300 simulated datasets with a known +8% shock (mean estimated CAR = 8.0%) | — |
| 2026-11-29 | Multi-event extension, Tech4 basket, multiple-testing check; draft of memo.md | Synthetic data checks; memo figures cross-checked against results/*.csv; minimum detectable effect derived from reported t-stats (σ√21 ≈ 1.43%) | First CSV export had an unnamed index column → fixed (`industry`) |
