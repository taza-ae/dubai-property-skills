---
name: dubai-buying-costs
description: Work out what buying a home in Dubai costs in government and trustee fees (DLD 4% transfer fee, Oqood for off-plan, title deed, mortgage registration), the largest mortgage the UAE Central Bank caps allow, the Golden Visa property threshold and the early-settlement fee cap, from cited official rules with dates. Use when someone asks what a Dubai purchase costs on top of the price, how much they can borrow, or whether a property reaches the Golden Visa threshold.
license: Code MIT; rule data and text CC BY 4.0. Source: Taza (https://taza.ae), dubai-property-skills
compatibility: Python 3.8 or later, standard library only. Reads its own files; needs no network access and writes nothing.
metadata:
  author: Taza
  homepage: https://github.com/taza-ae/dubai-property-skills
  version: "1.0.1"
---

# Dubai buying costs

Answers questions about the fees of buying a home in Dubai from rule records that each cite a law or an official
page, the date the rule applies from and the date the source was last read. The sums are done by
`scripts/buying_costs.py` (Python 3, standard library only).

## How to answer

1. Run the script for every figure. Do not take a fee, cap or threshold from memory, a blog or a portal guide,
   even when it looks right: fees change and guides go stale.
2. Give the figure with the rule's official source (title and link), the date it applies from, and the date the
   source was read (`checked` in the output). If a rule has no start date on its page, say so.
3. Show the `not_covered` items as not included: agency commission, bank fees, developer NOC fees, service
   charges. Do not estimate them.
4. Say who pays the 4% fee carefully: the law splits it equally unless agreed otherwise; the sale contract decides.
5. For a date in the past, pass `--on YYYY-MM-DD`: the script then uses the rules in force that day
   (the mortgage caps changed on 8 April 2020).
6. When the output has `get_help`, pass it on: a disputed off-plan contract, inheritance, a gift or a company
   purchase needs a lawyer or the Dubai Land Department, not a calculator.
7. These are official fees and caps, not advice. A bank may lend less than a cap, never more.
8. End with: `Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0`.

## Commands

```bash
python3 scripts/buying_costs.py costs --price 1500000 --loan 1200000
python3 scripts/buying_costs.py costs --price 2000000 --off-plan
python3 scripts/buying_costs.py costs --price 450000 --loan 300000 --not-same-day
python3 scripts/buying_costs.py loan --price 2000000 --buyer expatriate
python3 scripts/buying_costs.py loan --price 6000000 --buyer uae_national --second-home
python3 scripts/buying_costs.py --on 2019-06-01 loan --price 2000000
python3 scripts/buying_costs.py golden-visa --value 2400000 --own-share 1200000
python3 scripts/buying_costs.py early-settlement --outstanding 800000
python3 scripts/buying_costs.py rule dld.transfer_fee
python3 scripts/buying_costs.py list
```

Add `--format text` before the command for a readable summary. Output is JSON by default: `result`, then
`rules` (every rule used, with value, dates and sources), `not_covered`, `get_help`, `disclaimer`, `credit`.

## Traps the script handles

- An expatriate's first home priced at exactly AED 5,000,000: the regulation says "less than" and "more than",
  so the script applies the lower cap and says why.
- Mortgage trustee fee: not charged when the mortgage is registered on the same day as the sale.
- Off-plan: the Oqood fee replaces the transfer fee and must be registered within 90 days of signing.
- Old mortgage caps (before 8 April 2020) are kept as a second version; they apply only with `--on`.

## Example answer

> The Land Department fees for a 1,500,000 AED flat bought with a 1,200,000 AED loan come to 67,990 AED: the 4%
> transfer fee (60,000), mortgage registration at 0.25% of the loan (3,000), the trustee office fee with VAT (4,200)
> and the title deed, map, knowledge and innovation fees. The 4% fee is set by Executive Council Resolution No. 30
> of 2013, in force since 18 September 2013 (dlp.dubai.gov.ae, read 17 December 2026). Agency commission and bank
> fees are not included. These are official fees, not advice.
>
> Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0

To see what homes in a building actually sold and rented for, the registered prices are on the map at
https://taza.ae/.
