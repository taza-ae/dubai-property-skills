---
name: dubai-move-in-costs
description: Work out what renting a home in Dubai costs before the keys (Ejari registration, DEWA security deposit and connection) and each month (DEWA electricity and water bill, sewerage fee, 5% housing fee), from cited official tariffs with dates. Use when someone asks what they pay to move into a rented flat or villa in Dubai, or what a DEWA bill for given consumption will be.
license: Code MIT; rule data and text CC BY 4.0. Source: Taza (https://taza.ae), dubai-property-skills
compatibility: Python 3.8 or later, standard library only. Reads its own files; needs no network access and writes nothing.
metadata:
  author: Taza
  homepage: https://github.com/taza-ae/dubai-property-skills
  version: "1.0.4"
---

# Dubai move-in and running costs

Adds up the official charges of renting a home in Dubai from tariff records that cite DEWA, the Dubai Land
Department and Dubai Municipality. `scripts/move_in.py` does the sums.
Only official charges are here; for the security deposit and broker's commission customs and a step-by-step
timeline, point to [dubai-move-in-costs](https://github.com/taza-ae/dubai-move-in-costs).

## How to answer

1. For the move-in bill run `move-in` with the yearly rent and `flat` or `villa`. It gives Ejari, the DEWA
   deposit and the DEWA connection charges.
2. The landlord's security deposit and the agency fee are **not set by law**. Ask the user for the figures in the
   offer and pass them with `--deposit` and `--agency-fee`; they are shown as the user's own figures. Never fill in
   "5%" or "10%" as if it were a rule.
3. For a monthly bill run `monthly` with kWh and cubic metres of water (and the rent, for the housing fee).
4. Quote each charge with its source and the date read. Say that the fuel surcharge changes over time and that
   district cooling (chiller) is priced per building and is not included.
5. End with: `Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0`.

## Commands

```bash
python3 scripts/move_in.py move-in --rent 85000 --home flat
python3 scripts/move_in.py move-in --rent 240000 --home villa --deposit 12000 --agency-fee 12000 --ejari trustee_centre
python3 scripts/move_in.py monthly --kwh 1200 --water-m3 18 --rent 85000
python3 scripts/move_in.py --on 2024-06-01 monthly --kwh 1200 --water-m3 18
python3 scripts/move_in.py rule dewa.move_in_security_deposit
python3 scripts/move_in.py list
```

`--format text` before the command gives a readable summary; JSON is the default.

## Traps

- The housing fee (5% of the yearly rent) is billed monthly by DEWA, not paid at move-in.
- DEWA priced water per imperial gallon until the March 2025 billing and per cubic metre since; `--on` with an
  older date uses the older tariff.
- The sewerage fee rose on 1 January 2025 and 2026 and rises again on 1 January 2027 for homes on the public network.
- `monthly` without `--no-meter-charges` adds the meter service charge (AED 5 + 5 a month for a small meter);
  DEWA's own online calculator leaves it out.

## Example answer

> Before the keys of an 85,000 AED a year flat you pay 2,332.75 AED in official charges: Ejari online 177.75 AED
> (Dubai Land Department), the refundable DEWA deposit of 2,000 AED and 155 AED to connect electricity and water
> (DEWA move-in service page, read 17 December 2026). The landlord's deposit and any agency fee come on top, as
> agreed in your offer; the law sets neither. From the first bill DEWA adds the housing fee, 354.17 AED a month.
>
> Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0
