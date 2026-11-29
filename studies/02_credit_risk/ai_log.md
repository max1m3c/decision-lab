# AI log — Study 02

| Date | What the AI produced | How I checked it | Issue found / fix |
|---|---|---|---|
| 2026-11-29 | Loader and target definition (`load.py`) drafted with Claude from the July 2026 File Layout and User Guide | Target logic tested on a hand-built file (clean loan, defaulted loan, prepaid loan); field positions checked against the File Layout | First version counted loans that terminated early as "complete" → 2024 default rate inflated (2.7% instead of 1.7%, censoring bias). Fixed: a loan is complete only if it could be observed to month 24 before the performance cutoff |
| 2026-11-29 | Baseline logit models A and B (`model.py`) drafted with Claude | Checked that predictions had no missing values after a first run returned NaN metrics; decile calibration inspected visually; odds ratios checked for expected signs (FICO, LTV, DTI, house prices) | Missing DTI was silently dropped during fitting (pandas 3 keeps NaN when casting to string) → fixed with an explicit `missing` category |
