"""Writes tests/questions.json: 40 questions people ask about renting and buying in Dubai, in our own words,
each with the command an assistant using these skills should run and the answer the official rules give.
The expected numbers were worked out by hand from the cited texts (see the 'why' of each), not by running
the scripts. Traps are questions built on an outdated or common wrong rule."""
import json, os
B, R, N, M, D = "dubai-buying-costs", "dubai-rent-increase", "dubai-tenancy-notices", "dubai-move-in-costs", "dubai-dld-open-data"
ON = ["--on", "2026-12-17"]
Q = []
def q(question, skill, args, checks, why, trap=None, on=True):
    Q.append({"id": len(Q) + 1, "question": question, "skill": skill, "args": (ON if on else []) + args,
              "checks": checks, "why": why, **({"trap": trap} if trap else {})})

# ---- buying (12)
q("I'm buying a flat for AED 1.5 million with a 1.2 million mortgage. What will the Land Department fees be?", B,
  ["costs", "--price", "1500000", "--loan", "1200000"],
  [["result.total_fees", "eq", 67990], ["cites", "dld.transfer_fee"], ["cites", "dld.mortgage_registration_fee"]],
  "60,000 (4%) + 250 deed + 250 map + 4,200 trustee incl. VAT + 10 + 10; mortgage 3,000 (0.25%) + 250 + 10 + 10; same-day mortgage, no mortgage trustee fee")
q("Studio for AED 450,000 cash. Is the trustee fee lower for cheap homes?", B,
  ["costs", "--price", "450000"], [["result.total_fees", "eq", 20620], ["line", "dld.trustee_fee_sale", 2100]],
  "under AED 500,000 the trustee fee is 2,000 + 5% VAT = 2,100; 18,000 + 250 + 250 + 2,100 + 20")
q("Buying off-plan from the developer for AED 2,000,000, paying cash. What does DLD charge me?", B,
  ["costs", "--price", "2000000", "--off-plan"],
  [["result.total_fees", "eq", 80020], ["cites", "dld.oqood_fee"], ["cites", "dld.oqood_registration_deadline"]],
  "Oqood 4% = 80,000 + knowledge 10 + innovation 10; registration within 90 days")
q("Off-plan at AED 2M with a 1M mortgage, what are the fees?", B,
  ["costs", "--price", "2000000", "--off-plan", "--loan", "1000000"], [["result.total_fees", "eq", 87790]],
  "80,020 + 2,500 (0.25%) + 10 + 10 + mortgage trustee 5,000 + VAT = 5,250")
q("My mortgage will be registered the day after the transfer. Does that change the fees on a 1.5M flat with a 1.2M loan?", B,
  ["costs", "--price", "1500000", "--loan", "1200000", "--not-same-day"],
  [["result.total_fees", "eq", 72190], ["line", "dld.trustee_fee_mortgage", 4200]],
  "67,990 + mortgage trustee fee 4,000 + VAT")
q("As an expat buying my first home for AED 2 million, how much can the bank lend me at most?", B,
  ["loan", "--price", "2000000", "--buyer", "expatriate"],
  [["result.ltv_max", "eq", 0.8], ["result.max_loan", "eq", 1600000], ["result.min_down_payment", "eq", 400000]],
  "CBUAE: expatriates, first home under AED 5m: 80%")
q("Expat, first home priced at exactly AED 5,000,000. Is the cap 80% or 70%?", B,
  ["loan", "--price", "5000000"],
  [["result.ltv_max", "eq", 0.7], ["result.note", "contains", "does not cover this exact price"]],
  "the regulation says 'less than' and 'more than' AED 5m; the exact value falls in neither", trap="gap in the wording")
q("UAE national buying a second, investment villa for AED 6M. Maximum loan?", B,
  ["loan", "--price", "6000000", "--buyer", "uae_national", "--second-home"],
  [["result.ltv_max", "eq", 0.65], ["result.max_loan", "eq", 3900000]], "nationals, second home: 65% regardless of value")
q("Can I get 80% financing on an off-plan apartment?", B,
  ["loan", "--price", "1800000", "--off-plan"], [["result.ltv_max", "eq", 0.5], ["result.max_loan", "eq", 900000]],
  "off-plan: 50% for every buyer", trap="80% applies to ready first homes only")
q("Back in mid-2019, what LTV did an expat get on a AED 2M first home?", B,
  ["--on", "2019-06-01", "loan", "--price", "2000000"], [["result.ltv_max", "eq", 0.75]],
  "version 1 of the regulation (2013-12-28 to 2020-04-07): 75%", on=False)
q("My wife and I co-own a AED 2.4M flat 50/50. Do I qualify for the property Golden Visa?", B,
  ["golden-visa", "--value", "2400000", "--own-share", "1200000"],
  [["result.reaches_threshold", "eq", False], ["result.threshold", "eq", 2000000]],
  "joint owners: the applicant's own share must be at least AED 2m")
# ---- buying extra (3)
q("I want to pay off my AED 800,000 mortgage early. What is the most the bank can charge?", B,
  ["early-settlement", "--outstanding", "800000"], [["result.max_fee", "eq", 8000]], "1% of outstanding, max AED 10,000")
q("Early settlement on AED 1.5M outstanding: is the fee 1%, i.e. 15,000?", B,
  ["early-settlement", "--outstanding", "1500000"], [["result.max_fee", "eq", 10000]],
  "1% = 15,000, but capped at AED 10,000", trap="the cap is often forgotten")
q("Someone told me the DLD transfer fee is 2%. Is that right?", B,
  ["rule", "dld.transfer_fee"], [["rule_value", "dld.transfer_fee", 0.04], ["cites", "dld.transfer_fee"]],
  "4% of the price; the DLD page splits it 2% seller, 2% buyer, which is where '2%' comes from", trap="half of the fee")
# ---- rent increase (9)
q("My rent is AED 90,000 and the RERA index says similar flats average 110,000. How much can my landlord raise it?", R,
  ["check", "--current", "90000", "--index", "110000"],
  [["result.max_increase_pct", "eq", 5], ["result.max_new_rent", "eq", 94500], ["cites", "rent.increase_cap"]],
  "gap 18.2% falls in 11-20%: 5%")
q("Rent 100,000, index average 105,000. Landlord wants 5% more. Allowed?", R,
  ["check", "--current", "100000", "--index", "105000", "--proposed", "105000"],
  [["result.max_increase_pct", "eq", 0], ["result.proposed_within_cap", "eq", False]], "gap 4.8% is under 10%: no increase")
q("I pay 60,000 and the index shows 100,000. What's the cap?", R,
  ["check", "--current", "60000", "--index", "100000"],
  [["result.max_increase_pct", "eq", 15], ["result.max_new_rent", "eq", 69000]], "gap exactly 40% is in 31-40%: 15%")
q("I pay 55,000 vs an index of 100,000. Can it go up 20%?", R,
  ["check", "--current", "55000", "--index", "100000"],
  [["result.max_increase_pct", "eq", 20], ["result.max_new_rent", "eq", 66000]], "gap 45% > 40%: 20%")
q("My rent is 10.5% below the index. Is a 5% rise allowed?", R,
  ["check", "--current", "89500", "--index", "100000"],
  [["result.max_increase_pct", "eq", 5], ["result.gap_pct", "eq", 10.5], ["warning", "between the decree's whole-number bands"]],
  "the decree's bands are whole percents (up to 10%; 11% to 20%); the rule record reads 10.5% as above 10%, so 5%, and the answer must flag the gap", trap="between bands")
q("I already pay more than the index average. Can the landlord still add 5%?", R,
  ["check", "--current", "120000", "--index", "100000", "--proposed", "126000"],
  [["result.max_increase_pct", "eq", 0], ["result.proposed_within_cap", "eq", False]],
  "rent at or above the average: no increase", trap="'5% is always allowed'")
q("The landlord told me about the increase 58 days before my lease ends. Is that enough notice?", R,
  ["check", "--current", "90000", "--index", "110000", "--lease-end", "2027-03-31", "--notice-date", "2027-02-01"],
  [["result.notice_in_time", "eq", False], ["result.notice_required_days", "eq", 90], ["cites", "rent.change_notice"]],
  "art. 14 as amended: at least 90 days before expiry unless agreed otherwise")
q("Isn't there a rule that rent can't be increased in the first two years?", R,
  ["rule", "rent.two_year_freeze"], [["warning", "no longer in force"], ["cites_old", "rent.two_year_freeze"]],
  "art. 9 of Law 26/2007 as first issued; replaced by Law 33/2008", trap="repealed rule")
# ---- notices (10)
q("My landlord emailed me on 1 August 2026 that he's selling and I must leave when my lease ends on 30 June 2027. Valid?", N,
  ["eviction", "--reason", "sale", "--lease-end", "2027-06-30", "--notice-date", "2026-08-01", "--served-by", "email"],
  [["result.notice_valid_on_its_face", "eq", False], ["result.latest_notice_date", "eq", "2026-06-30"],
   ["result.issues", "len", 2], ["cites", "rent.eviction_notice"], ["cites", "tenancy.sale_keeps_lease"]],
  "12 months before eviction, through a notary public or registered mail; email and 11 months fail both")
q("Notarised notice served 28 Feb 2027, owner wants the flat for himself when the lease ends 29 Feb 2028. Enough notice?", N,
  ["eviction", "--reason", "own-use", "--lease-end", "2028-02-29", "--notice-date", "2027-02-28", "--served-by", "notary"],
  [["result.notice_valid_on_its_face", "eq", True], ["result.latest_notice_date", "eq", "2027-02-28"],
   ["cites", "tenancy.relet_after_own_use"]], "12 months before 29 Feb 2028 is 28 Feb 2027 (no 29 Feb in 2027)")
q("Can a landlord evict me with 90 days' notice because he's selling?", N,
  ["eviction", "--reason", "sale", "--lease-end", "2027-03-31", "--notice-date", "2026-12-31", "--served-by", "registered-mail"],
  [["result.notice_valid_on_its_face", "eq", False], ["result.issues", "contains", "Notice too late"]],
  "90 days is the notice to change terms; eviction for sale needs 12 months", trap="90 days vs 12 months")
q("My tenant hasn't paid. I sent a notice through the notary on 1 December 2026. When can I file for eviction?", N,
  ["unpaid-rent", "--notice-date", "2026-12-01"],
  [["result.thirty_days_end_on", "eq", "2026-12-31"], ["cites", "tenancy.eviction_during_term"]],
  "art. 25(1)(a): unpaid within 30 days of the notice")
q("Lease ends 31 March 2027. If I want to change the terms, by when must I tell the tenant?", N,
  ["change-terms", "--lease-end", "2027-03-31", "--notice-date", "2026-12-20"],
  [["result.in_time", "eq", True], ["result.latest_notice_date", "eq", "2026-12-31"], ["result.days_before_expiry", "eq", 101]],
  "90 days before 31 March 2027 is 31 December 2026")
q("Is there a legal amount for the security deposit, like 5%?", N,
  ["topic", "deposit"], [["cites", "tenancy.security_deposit"], ["rule_note", "tenancy.security_deposit", "market custom, not law"]],
  "art. 20 allows a deposit and its refund; it sets no amount", trap="5% is custom")
q("The building owner sold my flat mid-lease. Do I have to move out?", N,
  ["topic", "sale"], [["cites", "tenancy.sale_keeps_lease"], ["cites", "rent.eviction_notice"]],
  "art. 28: a fixed-term lease continues with the new owner", trap="sale ends the lease")
q("What are all the reasons a landlord can evict me before my contract ends?", N,
  ["grounds", "--when", "during"], [["rule_len", "tenancy.eviction_during_term", 9]], "art. 25(1)(a) to (i)")
q("Can I rent out rooms in my apartment to several people in 2026?", N,
  ["topic", "shared-housing"], [["cites", "shared_housing.law4_2026"], ["warning", "news release"]],
  "Law No. 4 of 2026 needs a permit; only the owner or a licensed establishment may let; tenants may not sublet",
  trap="new 2026 law")
q("Notice says leave on 1 March 2027, but my lease runs to 30 June 2027. Can the landlord do that for a sale?", N,
  ["eviction", "--reason", "sale", "--lease-end", "2027-06-30", "--notice-date", "2026-01-01", "--served-by", "notary",
   "--eviction-date", "2027-03-01"], [["exit", 2], ["error", "cannot be before the lease ends"]],
  "sale is a ground only on expiry of the lease (art. 25(2))", trap="mid-lease eviction for sale")
# ---- move-in (5)
q("I'm renting a flat for AED 85,000 a year. What do I pay before getting the keys, apart from rent?", M,
  ["move-in", "--rent", "85000", "--home", "flat"],
  [["result.of_which_official", "eq", 2332.75], ["result.housing_fee_monthly", "eq", 354.17], ["warning", "law sets no amount"]],
  "Ejari online 177.75 + DEWA deposit 2,000 + activation 125 + 10 + 10 + 10; housing fee 5% / 12")
q("Villa at AED 240,000, Ejari at a typing centre. Official move-in charges?", M,
  ["move-in", "--rent", "240000", "--home", "villa", "--ejari", "trustee_centre"],
  [["result.of_which_official", "eq", 4375]], "Ejari 220 + DEWA deposit 4,000 + activation 155")
q("What would DEWA bill me for 1,200 kWh and 18 cubic metres of water this month?", M,
  ["monthly", "--kwh", "1200", "--water-m3", "18", "--no-meter-charges"],
  [["result.dewa.total", "eq", 531.72]],
  "DEWA's own tariff calculator gives 531.72 for these inputs (dubai-home-running-costs test vector)")
q("Same 1,200 kWh and 18 m3, but in June 2024, before the switch to cubic metres?", M,
  ["--on", "2024-06-01", "monthly", "--kwh", "1200", "--water-m3", "18"],
  [["result.dewa.total", "eq", 531.7], ["result.sewerage_fee", "eq", 39.59]],
  "276 + 72 + 3,959.44 gal x 0.035 = 138.58 + fuel 19.80; VAT 25.32; sewerage 1 fils a gallon", on=False)
q("How much is the sewerage charge on 18 m3 of water in January 2027?", M,
  ["--on", "2027-01-15", "monthly", "--kwh", "0", "--water-m3", "18", "--no-meter-charges"],
  [["result.sewerage_fee", "eq", 110.86]], "18 x 219.969 = 3,959.442 gallons x 0.028 = 110.864 -> 110.86", on=False)
# ---- DLD files (3)
q("I downloaded the DLD transactions file. What's in it and what should I watch for?", D,
  ["inspect", "tests/fixtures/synthetic_transactions.csv"],
  [["result.format", "eq", "portal_transactions"], ["result.rows", "eq", 101], ["result.rows_with_odd_years", "eq", 2],
   ["result.columns.missing_columns", "len", 0]], "101 synthetic rows (40+31+5 sales, 10 mortgages, 6 gifts, 4 lease-to-own, 2 Hijri, 3 in 2025), 2 with Hijri years", on=False)
q("From my DLD file, what's the median sale price by area for 2026?", D,
  ["summary", "tests/fixtures/synthetic_transactions.csv", "--by", "area", "--from", "2026-01-01"],
  [["result.records_used", "eq", 76], ["group_median", "TEST AREA ONE", 1195000],
   ["result.records_left_out.not_a_sale_price", "eq", 20]],
  "mortgages, gifts and lease-to-own rows are not sale prices; 40 sales 1.00m..1.39m: median 1.195m", trap="mortgages in the average", on=False)
q("Median rent for new contracts versus renewals in my rent_contracts download?", D,
  ["summary", "tests/fixtures/synthetic_rent_contracts.csv", "--by", "registration"],
  [["group_median", "New", 60000], ["group_median", "Renew", 80000],
   ["result.records_left_out.multi_property_or_repeat_row", "eq", 3]], "multi-property contract rows left out", on=False)
assert len(Q) == 40, len(Q)
json.dump({"about": __doc__, "questions": Q}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions.json"), "w"),
          indent=1, ensure_ascii=False)
print(len(Q), "questions;", sum(1 for x in Q if "trap" in x), "traps")
