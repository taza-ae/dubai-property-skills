# Data

- `rules.csv`: one row per rule record used or carried by the skills (built by `tools/build.py`).
- `questions.csv`: the 40 test questions of `tests/questions.json` as one table (built by `tools/build.py`).
- `rules.json`: the same records with their full fields and the `sources` they cite.
- `extra.json`: the 11 records added in this repository, with their sources. Edit this file, then run
  `python3 tools/build.py`.
- `upstream/`: copies of files from the live repositories `taza-ae/dubai-property-rules`,
  `taza-ae/dubai-home-running-costs` and `taza-ae/dubai-property-codes`. `upstream/VERSIONS.json` gives the commit and
  SHA-256 of each copy. Do not edit them here; update the live repository and copy again.

## Columns of `rules.csv`

| Column | Meaning |
|---|---|
| `id` | Rule id, such as `dld.transfer_fee`. A rule that changed has one row per version, with the same id. |
| `skills` | The skills that use the rule, space separated; empty if no skill uses it. |
| `title` | What the rule is, in plain words. |
| `value` | The value as JSON text: a number (`0.04` = 4%), an amount in AED, a count, an object or a list of bands. Read it with `unit`. |
| `unit` | The unit of `value`, such as "share of the sale value" or "months". |
| `effective_from` | First day the version applies (YYYY-MM-DD). Empty when the official page gives no start date: the rule was in force when the page was read. |
| `until` | First day the version no longer applies. Empty when it still applies. |
| `kind` | `primary` (a law or the page of the authority that charges the fee) or `secondary` (an official release about a law whose text we could not find). |
| `source_ids` | Ids of the sources the record cites, space separated; details in `rules.json` → `sources`. |
| `source_urls` | Links of those sources, in the same order. |
| `where` | Article, section or heading in each source, separated by ` \| `. |
| `source_read_on` | Date each source was last read, in the same order as `source_ids`. |
| `from_repo` | Where the record was copied from: a `taza-ae` repository, or this repository. |

## Columns of `questions.csv`

| Column | Meaning |
|---|---|
| `id` | Question number, 1 to 40. |
| `skill` | The skill that should answer it. |
| `question` | The question, as a person might ask it. |
| `trap` | Empty for an ordinary question; otherwise what makes it a trap, such as an outdated rule or a gap in the wording. |
| `command` | The command an assistant using the skill should run, from the `skills/` folder. |
| `checks` | What the answer must contain, as JSON: `[path, "eq", value]`, `["cites", rule id]`, `["line", rule id, amount]` and similar. |
| `why` | How the expected answer follows from the cited texts, worked out by hand. |
