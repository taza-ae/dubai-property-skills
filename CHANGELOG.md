# Changes

## 1.0.2

- First release archived on Zenodo, with a DOI. Rules, scripts and answers are unchanged.

## 1.0.1

- Edition fix only: the Hugging Face card title no longer breaks its metadata. Rules, scripts and answers are
  unchanged.

## 1.0.0

- Five skills: `dubai-buying-costs`, `dubai-rent-increase`, `dubai-tenancy-notices`, `dubai-move-in-costs`,
  `dubai-dld-open-data`.
- Rules copied from `taza-ae/dubai-property-rules`, `taza-ae/dubai-home-running-costs` and
  `taza-ae/dubai-property-codes` at the commits in `data/upstream/VERSIONS.json`; 11 records added in
  `data/extra.json`. All sources the scripts cite for current rules re-read on 17 December 2026.
- 40 test questions with 13 traps, all passing; scripts run under a guard that blocks network use and writes.
- `data/rules.csv` and `data/questions.csv`: the records and the test questions as plain tables, also published on
  Hugging Face and Kaggle. The scripts leave no `__pycache__` folder behind.
