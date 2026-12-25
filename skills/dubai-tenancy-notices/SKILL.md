---
name: dubai-tenancy-notices
description: Answer Dubai tenancy questions about notice periods and eviction - the 12-month notice to evict on expiry for sale, own use, demolition or major repairs, the 30 days after a notice for unpaid rent, the 90-day notice to change terms, automatic renewal, security deposits, sale of a let home and the 2026 shared-housing law - from Law No. 26 of 2007 as amended by Law No. 33 of 2008, with articles, sources and dates. Use when a tenant or landlord in Dubai asks whether a notice is valid, how long they have, or on what grounds a tenant can be evicted.
license: Code MIT; rule data and text CC BY 4.0. Source: Taza (https://taza.ae), dubai-property-skills
compatibility: Python 3.8 or later, standard library only. Reads its own files; needs no network access and writes nothing.
metadata:
  author: Taza
  homepage: https://github.com/taza-ae/dubai-property-skills
  version: "1.0.4"
---

# Dubai tenancy notices and eviction

Checks a notice against the tenancy law of Dubai and lists the grounds on which a landlord may seek eviction.
Each rule cites the article it comes from. `scripts/notices.py` does the date arithmetic.

## How to answer

1. Find which case it is:
   - eviction **when the lease ends** (sale, own use, demolition, major repairs): `eviction`, 12 months' notice,
     served through a notary public or by registered mail;
   - eviction **during the lease** (unpaid rent, subletting, damage, illegal use and others): `grounds --when during`;
     for unpaid rent, `unpaid-rent` gives the end of the 30 days after the notice;
   - changing the rent or terms at renewal: `change-terms`, 90 days before expiry;
   - renewal, deposit, sale of the home, re-letting after own use, ending a lease early, shared housing: `topic`.
2. Run the command and report the result with the article, its official source and the date it was read.
3. A notice by email, WhatsApp, SMS or by hand does not meet the form the law asks for the 12-month and 30-day
   notices (notary public or registered mail). Say so, without telling anyone the notice is void: that is for the
   Rental Disputes Center.
4. Always pass on `get_help`. Only the Rental Disputes Center orders an eviction. Facts such as "the owner has no
   other suitable home" or "the sale is genuine" are for the Center; a contested case needs a lawyer.
5. Never advise a tenant to stop paying rent, change the locks, or a landlord to cut services.
6. End with: `Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0`.

## Commands

```bash
python3 scripts/notices.py eviction --reason sale --lease-end 2027-06-30 --notice-date 2026-05-01 --served-by notary
python3 scripts/notices.py eviction --reason own-use --lease-end 2027-06-30 --notice-date 2026-09-01 --served-by email
python3 scripts/notices.py unpaid-rent --notice-date 2026-12-01
python3 scripts/notices.py change-terms --lease-end 2027-03-31 --notice-date 2026-12-20
python3 scripts/notices.py grounds --when during
python3 scripts/notices.py topic deposit
python3 scripts/notices.py topic shared-housing
python3 scripts/notices.py rule tenancy.relet_after_own_use
python3 scripts/notices.py list
```

`--reason` is one of `sale`, `own-use`, `demolition`, `maintenance`. `--served-by` is one of `notary`,
`registered-mail`, `email`, `hand`, `whatsapp`, `sms`, `courier`, `other`. `--format text` before the command gives a
readable summary.

## Traps

- **"90 days' notice is enough to evict."** No: 90 days is for changing terms at renewal. Eviction on expiry for
  sale or own use needs 12 months.
- **"A sale ends the lease."** No: a fixed-term lease carries on with the new owner (art. 28). Sale is a ground
  for eviction only at expiry, with 12 months' notice.
- **"After evicting for own use the owner can re-let at once."** No: not to a third party for 2 years (3 for
  non-residential property), art. 26.
- **"The deposit is 5% by law."** No amount is set by law; the lease decides (art. 20).
- **Shared housing** (several unrelated people in one unit) needs a permit under Law No. 4 of 2026; this record
  comes from the Government of Dubai Media Office release, and occupancy limits are set by Dubai Municipality.
- Laws of other emirates and the DIFC differ. This skill covers the Emirate of Dubai only.

## Example answer

> For an eviction on 30 June 2027 because the owner is selling, the notice had to reach you by 30 June 2026, through
> a notary public or by registered mail (Law No. 26 of 2007, art. 25(2) as replaced by Law No. 33 of 2008;
> dlp.dubai.gov.ae, read 17 December 2026). A notice sent by email on 1 August 2026 is late and not in that form.
> Your lease also stays in force if the home is sold (art. 28). Only the Rental Disputes Center can order an
> eviction; if you disagree, that is where the case goes. This is the rule, not legal advice.
>
> Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0
