---
name: dubai-rent-increase
description: Check the largest rent increase a Dubai landlord may ask when a lease is renewed, under Decree No. 43 of 2013 and the 90-day notice of Law No. 26 of 2007 as amended, from cited official rules with dates. Use when a tenant or landlord in Dubai asks whether a rent increase is allowed, how much it can be, or whether the notice came in time. Needs the average rent from the official DLD Rental Index, which the user looks up.
license: Code MIT; rule data and text CC BY 4.0. Source: Taza (https://taza.ae), dubai-property-skills
compatibility: Python 3.8 or later, standard library only. Reads its own files; needs no network access and writes nothing.
metadata:
  author: Taza
  homepage: https://github.com/taza-ae/dubai-property-skills
  version: "1.0.4"
---

# Dubai rent increase

Works out the legal cap on a rent increase at renewal in Dubai. The cap depends on how far the current rent is
below the average rent of similar homes in the official DLD Rental Index. `scripts/rent_increase.py` does the sum.

## How to answer

1. Ask for three things if they are missing: the current yearly rent, the average rent the **DLD Rental Index**
   shows for this home (https://dubailand.gov.ae/en/eservices/rental-index/, for the contract end date), and the
   new rent asked. Never guess or estimate the index figure, and do not use an average from a portal or a news
   article: the decree refers to the official index only.
2. Run `check`. Report the gap, the band, the maximum new rent, and whether the asked rent is within it.
3. If the user gives the lease end and the date the notice arrived, add them: the law asks for 90 days' notice
   before expiry to change the rent, unless the lease says otherwise.
4. Quote the rule, its source and the date it was read. End with the credit line below.
5. If they disagree, the Rental Disputes Center decides (`get_help`). Do not tell anyone to stop paying rent.
6. New leases are not capped: the decree covers renewals of the same lease.

## Commands

```bash
python3 scripts/rent_increase.py check --current 90000 --index 110000
python3 scripts/rent_increase.py check --current 90000 --index 110000 --proposed 99000 --lease-end 2027-03-31 --notice-date 2026-12-20
python3 scripts/rent_increase.py bands
python3 scripts/rent_increase.py rule rent.two_year_freeze
python3 scripts/rent_increase.py list
```

`--format text` before the command gives a readable summary; JSON is the default.

## The bands (Decree 43/2013, art. 1)

| Rent below the index average by | Largest increase |
|---|---|
| up to 10% | none |
| 11% to 20% | 5% |
| 21% to 30% | 10% |
| 31% to 40% | 15% |
| more than 40% | 20% |

The decree writes the bands in whole percents, so a gap such as 10.5% sits between "up to 10%" and "11% to 20%". The
script reads it as above 10% (5% increase), as the rule record says, and prints a warning: for a real case the DLD
Rental Index calculator gives the official answer.

## Traps

- **"No increase in the first two years."** That was art. 9 of Law 26/2007 as first issued. Law 33/2008 replaced
  it. `rule rent.two_year_freeze` shows it as no longer in force; do not apply it.
- **"Increases are capped at 5% a year."** Wrong: the cap depends on the gap to the index, from 0 to 20%.
- **"The landlord can raise the rent mid-lease."** The decree speaks of renewing a lease (art. 1), and the law
  deals with changed terms at renewal (Law 26/2007 arts. 13 and 14 as amended). During the term, a change needs both
  sides' agreement; a dispute goes to the Rental Disputes Center.
- A rent already at or above the index average: no increase at all.

## Example answer

> Your rent of 90,000 AED is 18.2% below the index average of 110,000 AED, so the landlord may raise it by at most
> 5%, to 94,500 AED (Decree No. 43 of 2013, art. 1, in force since 18 December 2013; dlp.dubai.gov.ae, read
> 17 December 2026). The 99,000 AED asked is 4,500 AED over that cap. The notice also came 58 days before the
> lease ends, and Law No. 26 of 2007 art. 14 (as amended) asks for 90 unless your lease says otherwise. If you do
> not agree, the Rental Disputes Center can decide. This is the rule, not legal advice.
>
> Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0
