# AI log — Study 02

| Date | What the AI produced | How I checked it | Issue found / fix |
|---|---|---|---|
| 2026-11-29 | Loader and target definition (`load.py`) drafted with Claude from the July 2026 File Layout and User Guide | Target logic tested on a hand-built file (clean loan, defaulted loan, prepaid loan); field positions checked against the File Layout | First version counted loans that terminated early as "complete" → 2024 default rate inflated (2.7% instead of 1.7%, censoring bias). Fixed: a loan is complete only if it could be observed to month 24 before the performance cutoff |
