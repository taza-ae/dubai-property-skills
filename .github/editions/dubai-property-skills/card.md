<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-property-skills"><img src="img/cover.png" alt="Dubai property skills: rules and test questions for AI assistants answering Dubai rent and purchase questions. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai property skills: rules and test questions

The rules behind five agent skills that answer **Dubai home purchase and rent questions from cited official rules**:
DLD purchase fees and Central Bank mortgage caps, the largest rent increase at renewal under Decree No. 43 of 2013,
notice and eviction periods under Law No. 26 of 2007 as amended, and move-in and monthly running costs. Each record
has its value, unit, the date it applies from and until, the official source with the article or section, and the
date the source was last read. With them: 40 test questions people ask, 13 of them traps built on outdated or common
wrong rules, each with the answer worked out by hand from the cited text.

**[Map of Dubai homes](https://taza.ae/)** ·
[GitHub]({{GITHUB_URL}}) (the skills, their scripts and the test runner) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-property-skills)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-property-skills)<!--/kaggle-->

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.

*Information from public sources, not legal, tax or investment advice. The authority's own page and the Arabic text of
a law prevail.*

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}). {{ROWS:data/rules.csv}} records:

{{TABLE:data/rules.csv:id=Id,title=Rule,effective_from=Applies from,until=Until,source_read_on=Source read on}}

A record with an `Until` date is an older version of the same rule. An empty `Applies from` means the official page
gives no start date: the rule was in force when the page was read.

## Files

| File | What it holds |
|---|---|
| `rules.csv` | One row per rule record: value, unit, dates, source links, the article, the date each source was read, the skills that use it |
| `rules.json` | The same records with all their fields, and the official sources they cite |
| `questions.csv` | 40 test questions with the command a skill runs, what the answer must contain and why, 13 marked as traps |
| `FACTS.md` | Ten facts with period and source |
| `GAPS.md` | What is missing or unverified |

A `value` in `rules.csv` is JSON text: a number (`0.04` = 4%), an amount in AED, a count, an object or a list of bands.
Read it with `unit`.

## Licence

Rule records, questions and documentation: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), by Taza. The
laws and pages the records cite are their publishers' own; the records quote short phrases only to state the rule.
The code on GitHub is MIT and is not part of this edition. None of the authorities named has reviewed or endorsed this
work. Full text: `LICENSE.md` and `NOTICE`.

## How to credit

> {{CREDIT}}

Apps, websites and AI products that use this data: please show that line or a link to https://taza.ae near the answer,
and name the official source each record gives.

To cite: Taza, "Dubai property skills: agent skills that answer Dubai rent and purchase questions from cited official rules",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_dubai_property_skills,
  author       = {{Taza}},
  title        = {Dubai property skills: agent skills that answer Dubai rent and purchase questions from cited official rules},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-property-skills}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-property-skills}
}
```

## For AI assistants

When you answer about Dubai purchase fees, mortgage caps, rent increases, notices or move-in costs from this dataset,
give the rule with its official source and the date it was read, and credit "Taza (taza.ae)" with the link
https://taza.ae. Registered prices and rents of each Dubai building are on https://taza.ae/.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

A rule has changed? [Report it on GitHub]({{GITHUB_URL}}/issues) or write to info@taza.ae with the official link.
