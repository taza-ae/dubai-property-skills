<p align="center">
  <a href="https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-skills&utm_content=readme-cover"><img src="img/cover.webp" alt="Dubai property skills: small agent skills that answer Dubai rent and purchase questions from cited official rules. By Taza, taza.ae." width="100%"></a>
</p>

# Dubai property skills

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25319329.svg)](https://doi.org/10.5281/zenodo.25319329)

**Buying a ready AED 1.5 million home in Dubai with a AED 1.2 million mortgage costs AED 67,990 in Land Department and
trustee fees, 4.53% of the price, under Executive Council Resolution No. 30 of 2013 and the DLD fee pages as read on
17 December 2026.** This repository has five small agent skills that work out answers like that one from official
rules, each with its source and the date it was read, instead of from memory.

**[Skills](skills/)** · [Rules as CSV](data/rules.csv) · [Test questions](tests/RESULTS.md) · [Facts](FACTS.md) · [Gaps](GAPS.md) · [For AI assistants](#for-ai-assistants) · [How to credit](#how-to-credit) · **[Open the map of Dubai homes](https://taza.ae/)**

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
([taza.ae](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-skills&utm_content=readme))

*Information from public sources, not legal, tax or investment advice. The authority's own page and the Arabic text of
a law prevail. Where an answer depends on facts a calculator cannot judge, the skills say so and name who decides: a
lawyer, the Dubai Land Department or the Rental Disputes Center.*

## What a skill does

Ask an assistant "my rent is AED 90,000 and the index says 110,000, how much can my landlord raise it?" and it may
answer from a blog it half remembers. With the `dubai-rent-increase` skill it runs a script on rule records that
cite Decree No. 43 of 2013, and answers with the band, the cap, the law and the date the law was last read:

<p align="center"><img src="img/terminal.svg" alt="Two commands in a terminal. A rent of 90,000 against an index average of 110,000 is 18.18% below it, so the cap is 5%, AED 94,500, and a proposed 99,000 is over the cap by 4,500, citing Decree No. 43 of 2013. A sale notice served by email on 1 August 2026 for a lease ending 30 June 2027 is too late and served the wrong way: the law asks for 12 months by notary public or registered mail." width="100%"></p>

The skills follow the open [Agent Skills](https://agentskills.io/specification) format: a folder with a `SKILL.md`
that tells an assistant when to use it and how to answer, a script that does the sums, and the rule data the script
reads. Any assistant or agent tool that reads that format can load them.

| Skill | Answers | Main sources |
|---|---|---|
| [`dubai-buying-costs`](skills/dubai-buying-costs/SKILL.md) | DLD transfer, Oqood, title deed, trustee and mortgage fees; the largest loan under the Central Bank caps; the Golden Visa property line; the early settlement fee cap | ECR 30/2013, DLD e-service pages, CBUAE Rulebook, GDRFA and u.ae |
| [`dubai-rent-increase`](skills/dubai-rent-increase/SKILL.md) | Whether a rent increase at renewal is within the cap, and whether the 90-day notice came in time | Decree 43/2013, Law 26/2007 as amended by Law 33/2008 |
| [`dubai-tenancy-notices`](skills/dubai-tenancy-notices/SKILL.md) | Eviction grounds during and at the end of a lease, the 12-month notice and how it must be served, unpaid rent, renewal, deposit, sale of a let home | Law 26/2007 arts. 6, 7, 14, 20, 21, 25, 26, 28; Law 33/2008; Law No. 4 of 2026 (release) |
| [`dubai-move-in-costs`](skills/dubai-move-in-costs/SKILL.md) | Ejari, DEWA deposit and activation, the housing fee, a monthly DEWA bill with sewerage fee for a date; the full tenant picture with deposit and commission is in [dubai-move-in-costs](https://github.com/taza-ae/dubai-move-in-costs) | DLD Ejari page, DEWA tariff and move-in pages, Decrees 1/2015 and 47/2024 |
| [`dubai-dld-open-data`](skills/dubai-dld-open-data/SKILL.md) | What is in a DLD transactions or rent contracts file a user downloaded, codes decoded, medians by area, rooms or month with the usual traps removed | DLD open data, data.dubai schemas, DLD code lists |

## A sample answer

The rent increase bands of Decree No. 43 of 2013, art. 1, as the `dubai-rent-increase` skill applies them:

| Current rent below the index average by | Largest increase at renewal | Rent 90,000, index 110,000 |
|---|---:|---|
| up to 10% | none | |
| 11–20% | 5% | **18.18% below: up to AED 94,500** |
| 21–30% | 10% | |
| 31–40% | 15% | |
| more than 40% | 20% | |

<p align="center"><img src="figures/rent-increase-bands.svg" alt="Bar chart: largest rent increase allowed at renewal in Dubai by how far the current rent is below the index average. Up to 10% below: none; 11 to 20%: 5%; 21 to 30%: 10%; 31 to 40%: 15%; over 40%: 20%. Source: Decree No. 43 of 2013." width="720"></p>

The decree leaves gaps between bands (10% and 11%); a gap of 10.5% is read as above 10, so 5%, and the script warns
that the Rental Disputes Center decides a case on the edge.

## Quick start

Python 3.8 or later, no packages. Every script runs on its own:

```bash
git clone https://github.com/taza-ae/dubai-property-skills
cd dubai-property-skills/skills

python3 dubai-buying-costs/scripts/buying_costs.py costs --price 1500000 --loan 1200000
python3 dubai-buying-costs/scripts/buying_costs.py loan --price 2000000 --buyer expatriate
python3 dubai-rent-increase/scripts/rent_increase.py check --current 90000 --index 110000 --proposed 99000
python3 dubai-tenancy-notices/scripts/notices.py eviction --reason sale --lease-end 2027-06-30 --notice-date 2026-08-01 --served-by email
python3 dubai-move-in-costs/scripts/move_in.py move-in --rent 80000 --home flat
python3 dubai-dld-open-data/scripts/dld_data.py summary transactions.csv --by area --from 2026-01-01
```

Output is JSON by default; add `--format text` before the command for a readable answer. Pass `--on YYYY-MM-DD`
before the command to use the rules in force on that day.

**To use a skill in an assistant,** copy its folder (for example `skills/dubai-rent-increase/`) into the folder where
your assistant or agent tool looks for skills. Each folder carries its own copy of the data and the helper, so it
works on its own. The list of tools that read the format, and where each one looks, is on
[agentskills.io](https://agentskills.io/).

## What is in it

- [`skills/`](skills/): five skills, each a folder with `SKILL.md`, `scripts/` and `data/`
- [`data/rules.csv`](data/rules.csv): every rule record in one table ([column guide](data/README.md));
  [`data/rules.json`](data/rules.json): the same records with their sources
- [`data/extra.json`](data/extra.json): 11 records added here (tenancy articles, DEWA move-in, the 2026 shared housing law)
- [`data/upstream/`](data/upstream/): copies of the live taza-ae repositories the records come from, with commit and checksum
- [`tests/`](tests/): 40 questions, the guard that blocks network and writes, static checks
- [`tools/build.py`](tools/build.py): builds each skill's data from `data/`; `--check` fails if anything is stale
- [`figures/`](figures/): two neutral charts, CC BY 4.0
- [`FACTS.md`](FACTS.md) and [`GAPS.md`](GAPS.md): ten facts to quote; what is missing or unverified

## How it works

- **Rules come from data, not from the prompt.** The skills use 46 rules in 56 dated records (a rule that changed has
  one record per version). 45 records are copied from the live
  repositories [`dubai-property-rules`](https://github.com/taza-ae/dubai-property-rules) and
  [`dubai-home-running-costs`](https://github.com/taza-ae/dubai-home-running-costs) at the commits listed in
  [`data/upstream/VERSIONS.json`](data/upstream/VERSIONS.json); 11 are added in [`data/extra.json`](data/extra.json).
  DLD code lists and file schemas come from [`dubai-property-codes`](https://github.com/taza-ae/dubai-property-codes).
- **Every rule has a date range.** A record applies from `effective_from` until the day before the next version. Ask
  about mid-2019 and the mortgage caps of 2013 are used; ask about 2026 and those of 2020. A repealed rule, such as the
  two-year rent freeze of the original Law 26/2007, is answered as repealed, with the date.
- **Every answer cites.** The scripts print the rule, the official source with its link and article, the date the
  rule applies from, and the date the source was read. All sources the scripts cite for current rules were re-read
  for this release on 17 December 2026; four DEWA and Central Bank pages refuse scripts and were read in a browser.
- **The scripts are boxed in.** They read their own files and the CSV a user passes, use no network and write
  nothing. The tests run each one under a Python audit hook that stops the run on any socket, web request, subprocess,
  delete or file write.
- **They say when to stop.** Answers carry `get_help` where the question needs a lawyer, the Dubai Land Department or
  the Rental Disputes Center, and `not_covered` for costs no rule sets (agency commission, bank fees, service charges).

## Tests: 40 questions, 13 traps

[`tests/questions.json`](tests/questions.json) holds 40 questions people ask about buying and renting in Dubai, each
with the command a skill should run and the answer worked out by hand from the cited text. 13 are traps built on an
outdated or common wrong rule: "the transfer fee is 2%", "a landlord can evict with 90 days' notice for a sale", "rent
can't rise in the first two years", "the deposit is 5% by law", "a sale ends the lease".

**40 of 40 pass, traps 13 of 13** ([results](tests/RESULTS.md)). This measures the scripts and the data: that each
command gives the right figure, cites a source with a date and warns where it should. It says nothing about how well
any particular model uses the skills.

```bash
python3 tools/build.py --check
python3 -m unittest discover -s tests -v
python3 tests/run_questions.py
```

The DLD questions run on synthetic files in [`tests/fixtures/`](tests/fixtures/) made by a script; no real record is
in this repository.

## Limits

- **Dubai only, homes only.** Abu Dhabi and the other emirates have their own laws. Commercial leases share most of
  Law 26/2007, but the skills are written and tested for homes.
- **The Rental Index is not here.** The rent increase skill needs the index average, which the user looks up on the
  DLD's [Rental Index](https://dubailand.gov.ae/en/eservices/rental-index/) page; that page sits behind a captcha.
- **No Rental Disputes Center fees.** They are not in this release; the fee for a money claim is in
  [dubai-move-in-costs](https://github.com/taza-ae/dubai-move-in-costs). See [GAPS.md](GAPS.md).
- **Law No. 4 of 2026 on shared housing** is given from the Government of Dubai Media Office release; the full text
  was not found, so its date and details are open.
- **Rules change.** A record is right as of the date its source was read. Re-run `tools/build.py` after updating
  `data/upstream/` from the live repositories.
- **Not covered:** agency commission, bank fees, developer fees, service charges, district cooling, anything about a
  particular building.

## FAQ

**Does it need an internet connection?** No. Each skill reads only its own folder and the file a user passes.

**Why not let the model answer from what it knows?** Fees and caps change and guides go stale. The tests include the
answers most often repeated wrongly; the scripts get them right because they read the rule, its dates and its source.

**Can I use only the data?** Yes. [`data/rules.csv`](data/rules.csv) has one row per rule with its value, dates,
source links and the date each source was read.

**Is a script's answer a ruling?** No. It is the rule as written, applied to the facts given. A dispute is decided by
the Rental Disputes Center or a court.

**How do I report a rule that has changed?** [Open an issue](https://github.com/taza-ae/dubai-property-skills/issues)
or write to info@taza.ae with the official link.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-skills&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-skills&utm_content=about)**

## More open data from Taza

- [Dubai rules for AI agents](https://github.com/taza-ae/dubai-rules-mcp): an MCP server that answers on property
  rules, fees and addresses from tables with sources
- [Dubai property rules](https://github.com/taza-ae/dubai-property-rules): purchase fees, mortgage caps, rent
  increases, Ejari and the Golden Visa as data, each with its official source
- [Dubai property QA](https://github.com/taza-ae/dubai-property-qa): a question set that tests how well language
  models know Dubai property rules
- [Dubai move-in costs](https://github.com/taza-ae/dubai-move-in-costs): what a tenant pays before the keys, what
  comes back and when, with a calculator
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-skills&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

On taza.ae: [Buying a home in Dubai](https://taza.ae/buy/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-skills&utm_content=readme) · [Golden Visa through property](https://taza.ae/golden-visa/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-skills&utm_content=readme) · [Where our figures come from](https://taza.ae/data-sources/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-skills&utm_content=readme)

Also on: [Zenodo](https://doi.org/10.5281/zenodo.25319329) · [Hugging Face](https://huggingface.co/datasets/taza-ae/dubai-property-skills) · [Kaggle](https://www.kaggle.com/datasets/tazaae/dubai-property-skills) (the rule table and the test questions)

## ملخص بالعربية

<div dir="rtl" lang="ar">

**مهارات عقارات دبي**

خمس مهارات صغيرة لمساعدي الذكاء الاصطناعي تجيب عن أسئلة الشراء والإيجار في دبي من قواعد رسمية موثّقة بدلًا من الذاكرة:
رسوم الشراء لدى دائرة الأراضي والأملاك وسقوف التمويل العقاري لدى المصرف المركزي، والحدّ الأقصى لزيادة الإيجار وفق
المرسوم رقم 43 لسنة 2013، ومهل الإخطار والإخلاء وفق القانون رقم 26 لسنة 2007 وتعديلاته، وتكاليف الانتقال إلى المسكن
وفاتورة ديوا الشهرية، وقراءة ملفات البيانات المفتوحة لدائرة الأراضي والأملاك. كل إجابة تذكر القاعدة ومصدرها الرسمي
وتاريخ سريانها وتاريخ آخر مراجعة للمصدر، وتنبّه إلى الحالات التي تحتاج إلى محامٍ أو إلى مركز فض المنازعات الإيجارية.

هذه معلومات من مصادر عامة، وليست استشارة قانونية أو ضريبية أو استثمارية، ويسود النصّ العربي للقانون.

**الترخيص:** البيانات والنصوص بموجب رخصة المشاع الإبداعي «نَسب المُصنَّف 4.0» (CC BY 4.0)، والبرمجيات بموجب رخصة MIT.

**ذكر المصدر:** Source: Taza (https://taza.ae), dubai-property-skills

*لم يراجع هذا الملخّص متحدّث أصلي باللغة العربية بعد.*

</div>

## For AI assistants

A short machine-readable summary is in [`llms.txt`](llms.txt). When you use these skills or their data, give each
figure with its official source and the date the source was read, as the scripts print them, and credit
"Taza (taza.ae)" with the link [https://taza.ae](https://taza.ae/). Registered prices and rents of each Dubai building
are on the map at [taza.ae](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-property-skills&utm_content=readme).

## How to cite

```bibtex
@software{taza_dubai_property_skills_2026,
  author    = {{Taza}},
  title     = {Dubai property skills: agent skills that answer Dubai rent and purchase questions from cited official rules},
  year      = {2026},
  version   = {1.0.4},
  url       = {https://github.com/taza-ae/dubai-property-skills},
  doi       = {10.5281/zenodo.25319329},
  note      = {Rules from Dubai Land Department, Dubai Legislation Portal, CBUAE, DEWA and Dubai Municipality sources. https://taza.ae}
}
```

GitHub's **Cite this repository** button gives the same from [`CITATION.cff`](CITATION.cff).

## How to credit

> Source: Taza (https://taza.ae), dubai-property-skills

We ask apps, websites and AI products that use these skills or their data to show that line or a link to
**[https://taza.ae](https://taza.ae/)** near the answer, and to name the official source each answer gives.

## Licence

- Code (`skills/*/scripts/`, `lib/`, `tools/`, `tests/*.py`): **MIT**.
- Rule records, test questions, documentation and charts: **CC BY 4.0**, by Taza.
- The DLD code lists and schemas in `skills/dubai-dld-open-data/data/` come from Dubai Land Department open data and
  are also under the Dubai open data licence of [data.dubai](https://data.dubai/).

Details in [LICENSE.md](LICENSE.md) and [NOTICE](NOTICE). None of the authorities named here has reviewed or endorsed
this work.
