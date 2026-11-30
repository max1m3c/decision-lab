# AI log, study 03

| Date | What the AI produced | How it was checked | Issue found and fix |
|---|---|---|---|
| 2026-11-29 | Download scripts for ratios, SIRENE and BODACC (`download.py`) | Run on the real sources; columns and first rows printed after each download | BODACC portal API refused anonymous exports (HTTP 429) → switched to the DILA bulk archive (`bodacc_dila.py`) |
| 2026-11-29 | BODACC archive reader (`parse_bodacc.py`) | Nested archives tested on a hand-built file; yearly opening counts compared with French Treasury figures (2019: 49,494 vs about 50,000; 2020: 31,208 vs about 31,000) | `2024.tar.gz` is an uncompressed tar despite its name; two 2024 daily files are 7z archives and were skipped (2 of about 255 days) |
| 2026-11-30 | Panel and target (`build.py`) | Default rates by cohort checked against the known COVID dip and catch-up | First version ran out of memory (merge of 6.6M rows with all judgments) → rewritten with `merge_asof`. SIRENE size band and status dropped as they can reflect the failure (information from the future) |
| 2026-11-30 | Models, recalibration and projection (`model.py`) | Tested on 2023 and 2024 accounts never used in training; recalibration fitted on 2023 and checked on 2024 | Unseen categories caused a mismatch between one-hot columns and labels → fixed by always including an "unknown" category |
| 2026-11-30 | Version 2 on scoring dates with filing signals (`build_scoring.py`, `model_scoring.py`) | Same test and check years; models with and without the new variables compared | First projection date (1 December 2026) showed most companies as late filers because the open accounts file lags by about a year → moved to 1 January 2026. Model ran out of memory on the full panel → only the needed dates and columns are loaded |
