---
name: dubai-dld-open-data
description: Read an official Dubai Land Department open-data file (transactions or rent contracts, from the Dubai Data portal or the DLD website's CSV download) that the user has saved - check its columns, decode its codes, keep only real sale prices, and give counts, medians and quartiles by area, rooms, type, usage, new-or-renewal or month. Use when someone has a DLD CSV and asks what is in it, what a code means, or what typical prices or rents were.
license: Code MIT; code lists CC BY 4.0; DLD data under the Dubai Data portal's open data licence. Source: Taza (https://taza.ae), dubai-property-skills
compatibility: Python 3.8 or later, standard library only. Reads its own files; needs no network access and writes nothing.
metadata:
  author: Taza
  homepage: https://github.com/taza-ae/dubai-property-skills
  version: "1.0.3"
---

# Reading a DLD open-data file

Reads a transactions or rent-contracts file the user downloaded from the Dubai Data portal (data.dubai) or from
the DLD website (https://dubailand.gov.ae/en/open-data/real-estate-data/). The code lists come from the
`dubai-property-codes` repository. `scripts/dld_data.py` reads `.csv` or `.csv.gz`.

## How to answer

1. Ask for the path of the file. The script does not download anything; the user gets the file from the portal.
2. Run `inspect` first: it names the file type, counts rows, gives the date range and compares the columns with
   the schema. Pass on the `watch_for` notes that matter for the question.
3. Run `summary` for typical prices or rents. It keeps only sale-price procedures in transactions, counts each
   rent contract once and keeps contracts of one property, pools groups under 30 records, and lists what it left
   out. Report medians and quartiles with the number of records and the period.
4. Use `decode` for a single code (`decode procedure 11`, `decode ejari_property_sub_type 1`).
5. Do not group by building, project or person, and do not value a single home from these figures. The script
   offers no such option. Say that the medians describe registered deals in the file, not a valuation.
6. Credit the data to the Dubai Land Department and the code lists and script with:
   `Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0`.

## Commands

```bash
python3 scripts/dld_data.py inspect ~/Downloads/transactions.csv.gz
python3 scripts/dld_data.py summary ~/Downloads/transactions.csv.gz --by rooms --from 2026-01-01 --to 2026-06-30 --usage Residential
python3 scripts/dld_data.py summary ~/Downloads/rent_contracts.csv --by registration --from 2026-01-01
python3 scripts/dld_data.py decode procedure 102
python3 scripts/dld_data.py codes
```

`--by` is one of `area`, `rooms`, `type`, `usage`, `registration`, `month`.

## Traps

- `actual_worth` is filled for gifts and mortgages too: an average of the whole file is not a sale price.
- Lease-to-own registrations are filed twice, once as a sale and once as a mortgage.
- One rent contract with several properties has one row per property.
- A few dates carry Hijri years (1416) and some rent contracts start centuries ahead.
- The DLD website export uses different column names from the portal file; the script knows both. Its date format
  was not seen in a real export here; if dates are skipped, check them with `inspect`.
