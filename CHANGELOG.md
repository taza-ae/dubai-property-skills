# Changes

## 1.0.4

Every figure and answer is unchanged.

- Golden Visa (`golden_visa.property_threshold`, `golden_visa.validity`, `golden_visa.fees`): the Dubai Land Department
  took its service page off dubailand.gov.ae (seen on 25 December 2026). The records, copied again from
  dubai-property-rules 1.0.4, name GDRFA Dubai's live page first and the Internet Archive's copy of the DLD page of
  23 December 2026 for the DLD wording and fees.

## 1.0.3

Every rule, figure and answer is unchanged.

- DEWA's move-in page now has an archived copy, of 14 July 2026, with the same deposit and activation charges.
- GAPS.md says where the Rental Disputes Center publishes its fees and where the fee for a money claim is given.
- The starter notebook reads the tables of the release it came with.
- Checks of the links and of the release number, the one in each skill included, on every push.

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
