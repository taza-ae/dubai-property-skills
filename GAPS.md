# Gaps

What this release does not know, or knows only in part. A cell we could not verify at an official source is left
empty rather than filled from memory. Status as of 17 December 2026.

## Not in the data

| What | Why | What the skills do |
|---|---|---|
| Rental Disputes Center fees | Not added to this release. The fee pages on dubailand.gov.ae return "not found"; the fees are on the service pages of rdc.gov.ae. The fee for a money claim is in [dubai-move-in-costs](https://github.com/taza-ae/dubai-move-in-costs). | Name the Rental Disputes Center and link it, give no fee. |
| DLD Rental Index averages | The index is behind a captcha on the DLD site. | The rent increase skill asks the user for the index average. |
| Full text of Law No. 4 of 2026 on shared housing | Not found in the Dubai Legislation Portal on 17 December 2026; the record uses the Government of Dubai Media Office release. | Say the law exists, what the release says, and that its date and details should be checked; `effective_from` is empty. |
| A legal amount for a tenant's security deposit | Law 26/2007 arts. 20 and 21 require a deposit to be returned, but set no amount. 5% or 10% is market custom. | Say there is no legal amount; add none to totals unless given. |
| Housing fee for owners who live in their home | No official page we could read sets out the basis. | Housing fee is given for tenants only. |
| Agency commission, bank and developer fees, service charges | Not set by a public rule. | Listed as `not_covered`; never estimated. |

## Read, with a caveat

- **Expatriate loan cap at exactly AED 5,000,000.** The Central Bank text says "less than" AED 5 million for 80% and
  "more than" for 70%; exactly 5 million is in neither. The script uses the lower cap and says why.
- **DEWA activation charges.** DEWA's move-in page lists the charges without saying whether VAT is added. The script
  shows them as listed.
- **DEWA move-in page.** The figures were read in a browser on 17 December 2026; the Internet Archive's copy of
  14 July 2026 shows the same deposit and activation charges.
- **DLD website "Download as CSV" files.** The column names were read from the table header of the DLD's own page.
  We have not seen a real exported file, so its date format is untested; the reader accepts the common formats and
  says when a date cannot be read.
- **Dates read on 13 December 2026, not re-read.** The records copied from `dubai-property-rules` and
  `dubai-home-running-costs` keep their own `checked` date of 13 December 2026; their sources were re-read on
  17 December 2026. Three historical sources were not re-read because they do not change: the Internet Archive
  copies of DEWA's tariff page (past fuel surcharges), the 2013 version of the Central Bank mortgage regulations, and
  DEWA's February 2025 news item on the switch to cubic metres.
- **Arabic summary** in the README has not yet been read by a native speaker.

## Not covered on purpose

Other emirates; commercial leases; anything about a particular building, project or person; prices and rents.
