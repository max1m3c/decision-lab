# Decision Lab — Maxime Cambione

**Business analyst & applied econometrician. I turn vague business questions into measurable, defensible decisions, using causal inference, public data and AI-assisted workflows that are checked rather than trusted blindly.**

MSc MIASHS – Business & Data Analytics (Université Grenoble Alpes), applied economics & econometrics track.
Work-study at CPAM de l'Isère (French public health insurance): process audits, Python/VBA automation, dashboards.

---

## How I work

Every study follows the same 8-step method ([FRAMEWORK.md](FRAMEWORK.md)):
**vague question → decision → KPIs → identification → data audit → estimation → robustness → governance → 1-page memo.**

AI tools (LLMs) are used for speed: code drafts, documentation, literature scan.
Every AI contribution is logged and checked; errors found are reported in each study's `ai_log.md`.

## Studies

| # | Executive question | Method | Data (public) | Status |
|---|---|---|---|---|
| 00 | Does adopting AI speed up pharma R&D? | Difference-in-differences | PatentsView (USPTO) | Done (MSc thesis), memo to write |
| 01 | Did markets reprice industries after ChatGPT's release? | Event study, Fama-French 5 factors, placebo inference | Kenneth French Data Library | In progress |
| 02 | Which borrowers will default, and can we explain why to a regulator? | Logit scorecard vs gradient boosting, explainability, model card | Freddie Mac Single-Family Loan-Level Dataset | Planned |
| 03 | How fast did ECB rate hikes (2022-23) pass through to corporate loan rates, by country? | Panel local projections | ECB Data Portal (MIR, BSI) | Planned |

## Stack
Python (pandas, statsmodels, DoubleML) · R (fixest, did) · SQL · Excel/VBA · Power BI · Git

## Reproduce
```bash
uv sync
uv run python studies/01_genai_repricing/src/run.py              # downloads public data
uv run python studies/01_genai_repricing/src/run.py --synthetic  # offline pipeline check
```
