# Test results

`python3 tests/run_questions.py` on 17 December 2026, rules as read that day.

**40 of 40 questions pass; traps 13 of 13.**

What is tested: for each question, the command a skill tells an assistant to run, under a guard that stops the run on
any network use, subprocess, delete or file write. A question passes when the figures equal the answers worked out by
hand from the cited text, the expected warnings and help notes are there, and every rule in the answer cites an
official https source with the date it was read and the credit line. This is a test of the scripts and the data, not
of any language model.

A trap is a question built on an outdated or common wrong rule. The answers to the DLD file questions (38 to 40) come
from the synthetic files in `tests/fixtures/`.

| # | Skill | Question | Trap | Result |
|---|---|---|---|---|
| 1 | buying-costs | I'm buying a flat for AED 1.5 million with a 1.2 million mortgage. What will the Land Department fees be? |  | pass |
| 2 | buying-costs | Studio for AED 450,000 cash. Is the trustee fee lower for cheap homes? |  | pass |
| 3 | buying-costs | Buying off-plan from the developer for AED 2,000,000, paying cash. What does DLD charge me? |  | pass |
| 4 | buying-costs | Off-plan at AED 2M with a 1M mortgage, what are the fees? |  | pass |
| 5 | buying-costs | My mortgage will be registered the day after the transfer. Does that change the fees on a 1.5M flat with a 1.2M loan? |  | pass |
| 6 | buying-costs | As an expat buying my first home for AED 2 million, how much can the bank lend me at most? |  | pass |
| 7 | buying-costs | Expat, first home priced at exactly AED 5,000,000. Is the cap 80% or 70%? | gap in the wording | pass |
| 8 | buying-costs | UAE national buying a second, investment villa for AED 6M. Maximum loan? |  | pass |
| 9 | buying-costs | Can I get 80% financing on an off-plan apartment? | 80% applies to ready first homes only | pass |
| 10 | buying-costs | Back in mid-2019, what LTV did an expat get on a AED 2M first home? |  | pass |
| 11 | buying-costs | My wife and I co-own a AED 2.4M flat 50/50. Do I qualify for the property Golden Visa? |  | pass |
| 12 | buying-costs | I want to pay off my AED 800,000 mortgage early. What is the most the bank can charge? |  | pass |
| 13 | buying-costs | Early settlement on AED 1.5M outstanding: is the fee 1%, i.e. 15,000? | the cap is often forgotten | pass |
| 14 | buying-costs | Someone told me the DLD transfer fee is 2%. Is that right? | half of the fee | pass |
| 15 | rent-increase | My rent is AED 90,000 and the RERA index says similar flats average 110,000. How much can my landlord raise it? |  | pass |
| 16 | rent-increase | Rent 100,000, index average 105,000. Landlord wants 5% more. Allowed? |  | pass |
| 17 | rent-increase | I pay 60,000 and the index shows 100,000. What's the cap? |  | pass |
| 18 | rent-increase | I pay 55,000 vs an index of 100,000. Can it go up 20%? |  | pass |
| 19 | rent-increase | My rent is 10.5% below the index. Is a 5% rise allowed? | between bands | pass |
| 20 | rent-increase | I already pay more than the index average. Can the landlord still add 5%? | '5% is always allowed' | pass |
| 21 | rent-increase | The landlord told me about the increase 58 days before my lease ends. Is that enough notice? |  | pass |
| 22 | rent-increase | Isn't there a rule that rent can't be increased in the first two years? | repealed rule | pass |
| 23 | tenancy-notices | My landlord emailed me on 1 August 2026 that he's selling and I must leave when my lease ends on 30 June 2027. Valid? |  | pass |
| 24 | tenancy-notices | Notarised notice served 28 Feb 2027, owner wants the flat for himself when the lease ends 29 Feb 2028. Enough notice? |  | pass |
| 25 | tenancy-notices | Can a landlord evict me with 90 days' notice because he's selling? | 90 days vs 12 months | pass |
| 26 | tenancy-notices | My tenant hasn't paid. I sent a notice through the notary on 1 December 2026. When can I file for eviction? |  | pass |
| 27 | tenancy-notices | Lease ends 31 March 2027. If I want to change the terms, by when must I tell the tenant? |  | pass |
| 28 | tenancy-notices | Is there a legal amount for the security deposit, like 5%? | 5% is custom | pass |
| 29 | tenancy-notices | The building owner sold my flat mid-lease. Do I have to move out? | sale ends the lease | pass |
| 30 | tenancy-notices | What are all the reasons a landlord can evict me before my contract ends? |  | pass |
| 31 | tenancy-notices | Can I rent out rooms in my apartment to several people in 2026? | new 2026 law | pass |
| 32 | tenancy-notices | Notice says leave on 1 March 2027, but my lease runs to 30 June 2027. Can the landlord do that for a sale? | mid-lease eviction for sale | pass |
| 33 | move-in-costs | I'm renting a flat for AED 85,000 a year. What do I pay before getting the keys, apart from rent? |  | pass |
| 34 | move-in-costs | Villa at AED 240,000, Ejari at a typing centre. Official move-in charges? |  | pass |
| 35 | move-in-costs | What would DEWA bill me for 1,200 kWh and 18 cubic metres of water this month? |  | pass |
| 36 | move-in-costs | Same 1,200 kWh and 18 m3, but in June 2024, before the switch to cubic metres? |  | pass |
| 37 | move-in-costs | How much is the sewerage charge on 18 m3 of water in January 2027? |  | pass |
| 38 | dld-open-data | I downloaded the DLD transactions file. What's in it and what should I watch for? |  | pass |
| 39 | dld-open-data | From my DLD file, what's the median sale price by area for 2026? | mortgages in the average | pass |
| 40 | dld-open-data | Median rent for new contracts versus renewals in my rent_contracts download? |  | pass |
