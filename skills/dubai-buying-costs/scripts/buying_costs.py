#!/usr/bin/env python3
"""Costs of buying a home in Dubai, from cited official rules.

  python3 buying_costs.py costs --price 1500000 [--loan 1200000] [--off-plan] [--not-same-day] [--kind apartment_or_villa]
  python3 buying_costs.py loan --price 2000000 [--buyer expatriate|uae_national] [--second-home] [--off-plan]
  python3 buying_costs.py golden-visa --value 2000000 [--own-share 1000000]
  python3 buying_costs.py early-settlement --outstanding 500000
  python3 buying_costs.py rule dld.transfer_fee
  python3 buying_costs.py list

Global options before the command: --on YYYY-MM-DD (rules in force that day), --format json|text.
Reads only this skill's data/rules.json. No network, writes nothing.
Source: Taza (https://taza.ae), dubai-property-skills. Code MIT, data CC BY 4.0.
"""
import argparse
import os
import sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import taza_rules as t  # noqa: E402

NOT_COVERED = [
    "agency commission (set by agreement, not by a public fee schedule)",
    "bank arrangement, valuation and insurance fees (each bank's own tariff; only the CBUAE caps are here)",
    "developer fees such as NOC charges, and service charges",
    "gift, inheritance and company transfers",
]
HELP = [
    "A disputed off-plan contract, a developer delay or a cancelled sale: a lawyer, or the Dubai Land Department.",
    "Inheritance, gifts, joint ownership shares or buying through a company: a lawyer.",
]


def _line(lines, rule_id, label, amount, payer="buyer"):
    lines.append({"rule": rule_id, "label": label, "amount": t.money(amount), "payer": payer})


def costs(price, loan, off_plan, kind, same_day, on):
    if price <= 0 or loan < 0:
        raise ValueError("price must be positive and loan not negative")
    if loan > price:
        raise ValueError("loan is larger than the price")
    vat = t.value("uae.vat_rate", on)
    lines, used, warnings = [], ["uae.vat_rate"], []
    if off_plan:
        _line(lines, "dld.oqood_fee", "Oqood registration fee, 4% of the price", price * t.value("dld.oqood_fee", on))
        used += ["dld.oqood_fee", "dld.oqood_registration_deadline"]
    else:
        _line(lines, "dld.transfer_fee", "DLD transfer fee, 4% of the price", price * t.value("dld.transfer_fee", on),
              payer="seller and buyer equally unless agreed otherwise; shown in full")
        _line(lines, "dld.title_deed_fee", "Title deed", t.value("dld.title_deed_fee", on))
        _line(lines, "dld.map_fee", "Map fee", t.value("dld.map_fee", on)[kind])
        fee = None
        for band in t.value("dld.trustee_fee_sale", on):
            if ("sale_value_lt" in band and price < band["sale_value_lt"]) or \
               ("sale_value_gte" in band and price >= band["sale_value_gte"]):
                fee = band["fee"]
        _line(lines, "dld.trustee_fee_sale", "Trustee office fee + 5% VAT", fee * (1 + vat))
        used += ["dld.transfer_fee", "dld.title_deed_fee", "dld.map_fee", "dld.trustee_fee_sale"]
    _line(lines, "dld.knowledge_fee", "Knowledge fee", t.value("dld.knowledge_fee", on))
    _line(lines, "dld.innovation_fee", "Innovation fee", t.value("dld.innovation_fee", on))
    used += ["dld.knowledge_fee", "dld.innovation_fee"]
    if loan > 0:
        _line(lines, "dld.mortgage_registration_fee", "Mortgage registration, 0.25% of the loan",
              loan * t.value("dld.mortgage_registration_fee", on))
        if not off_plan:
            _line(lines, "dld.title_deed_fee", "Title deed for the mortgage", t.value("dld.title_deed_fee", on))
        _line(lines, "dld.knowledge_fee", "Knowledge fee (mortgage)", t.value("dld.knowledge_fee", on))
        _line(lines, "dld.innovation_fee", "Innovation fee (mortgage)", t.value("dld.innovation_fee", on))
        trustee = t.value("dld.trustee_fee_mortgage", on)
        if off_plan:
            _line(lines, "dld.trustee_fee_mortgage", "Trustee fee for the mortgage + 5% VAT", trustee["off_plan"] * (1 + vat))
        elif not same_day:
            _line(lines, "dld.trustee_fee_mortgage", "Trustee fee for the mortgage + 5% VAT", trustee["completed"] * (1 + vat))
        used += ["dld.mortgage_registration_fee", "dld.trustee_fee_mortgage"]
        cap = max_loan(price, "expatriate", True, off_plan, on)["max_loan"]
        if loan > max_loan(price, "uae_national", True, off_plan, on)["max_loan"]:
            warnings.append("The loan is above every CBUAE loan-to-value cap for this price; check it with `loan`.")
        elif loan > cap:
            warnings.append("The loan is above the cap for an expatriate's first home; check it with `loan`.")
    total = t.money(sum(l["amount"] for l in lines))
    four = price * t.value("dld.oqood_fee" if off_plan else "dld.transfer_fee", on)
    result = {"price": price, "loan": loan, "off_plan": off_plan, "lines": lines, "total_fees": total,
              "share_of_price_pct": t.money(total / price * 100),
              "who_pays_the_4pct": ("The fee is shown in full. Executive Council Resolution 30/2013 says it is shared "
                                    "equally by seller and buyer unless they agree otherwise; the DLD page lists "
                                    "seller 2%% and buyer 2%%. In practice the sale contract decides; if the buyer "
                                    "pays half, subtract %s." % t._fmt(t.money(four / 2)))}
    return result, used, warnings


def max_loan(price, buyer, first_home, off_plan, on):
    if price <= 0:
        raise ValueError("price must be positive")
    home = "off_plan" if off_plan else ("first" if first_home else "second_or_investment")
    rows = t.value("cbuae.ltv", on)
    ltv, note = None, None
    for r in rows:
        if r["home"] != home or r["buyer"] not in (buyer, "any"):
            continue
        if "property_value_lt" in r and not price < r["property_value_lt"]:
            continue
        if "property_value_lte" in r and not price <= r["property_value_lte"]:
            continue
        if "property_value_gt" in r and not price > r["property_value_gt"]:
            continue
        ltv = r["ltv_max"]
        break
    if ltv is None:
        ltv = min(r["ltv_max"] for r in rows if r["home"] == home and r["buyer"] in (buyer, "any"))
        note = ("The regulation's wording does not cover this exact price (it says 'less than' and 'more than' "
                "AED 5 million for expatriates); the lower cap is applied. Ask the bank.")
    loan = t.money(price * ltv)
    out = {"price": price, "buyer": buyer, "home": home, "ltv_max": ltv, "max_loan": loan,
           "min_down_payment": t.money(price - loan)}
    if note:
        out["note"] = note
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    p.add_argument("--on", help="date YYYY-MM-DD, default today")
    p.add_argument("--format", default="json", choices=["json", "text"])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("costs")
    a.add_argument("--price", type=float, required=True)
    a.add_argument("--loan", type=float, default=0)
    a.add_argument("--off-plan", action="store_true")
    a.add_argument("--not-same-day", action="store_true", help="mortgage registered on another day than the transfer")
    a.add_argument("--kind", default="apartment_or_villa", choices=["apartment_or_villa", "land_unified_map", "land_outside_dm"])
    a = sub.add_parser("loan")
    a.add_argument("--price", type=float, required=True)
    a.add_argument("--buyer", default="expatriate", choices=["expatriate", "uae_national"])
    a.add_argument("--second-home", action="store_true")
    a.add_argument("--off-plan", action="store_true")
    a = sub.add_parser("golden-visa")
    a.add_argument("--value", type=float, required=True, help="value of the property or properties")
    a.add_argument("--own-share", type=float, help="value of the applicant's own share when owned jointly")
    a = sub.add_parser("early-settlement")
    a.add_argument("--outstanding", type=float, required=True)
    a = sub.add_parser("rule")
    a.add_argument("id")
    sub.add_parser("list")
    args = p.parse_args(argv)
    on = args.on or t.today()
    if args.on:
        t.parse_date(args.on, "--on")
    warnings, help_needed, not_covered = [], [], None

    if args.cmd == "list":
        return t.emit({"rules": t.rule_ids()}, [], on, args.format)
    if args.cmd == "costs":
        result, used, warnings = costs(args.price, args.loan, args.off_plan, args.kind, not args.not_same_day, on)
        not_covered, help_needed = NOT_COVERED, HELP
    elif args.cmd == "loan":
        result = max_loan(args.price, args.buyer, not args.second_home, args.off_plan, on)
        used = ["cbuae.ltv", "cbuae.down_payment_source", "cbuae.tenor_max", "cbuae.dbr_max", "cbuae.income_multiple_max"]
        result["also"] = ("These are maximums. A bank may lend less, and the loan must also fit the 50% debt-burden "
                          "and income-multiple caps, which need the buyer's income.")
    elif args.cmd == "golden-visa":
        threshold = t.value("golden_visa.property_threshold", on)
        counted = args.value if args.own_share is None else args.own_share
        result = {"value_counted": counted, "threshold": threshold, "reaches_threshold": counted >= threshold,
                  "also": "Other conditions (title deed, bank letter if mortgaged, being in the UAE) are in the rule "
                          "records; the visa itself is issued by the GDRFA, not by this check."}
        used = ["golden_visa.property_threshold", "golden_visa.validity", "golden_visa.fees"]
        help_needed = ["Visa eligibility is decided by the GDRFA and the Dubai Land Department; ask them or a lawyer."]
    elif args.cmd == "early-settlement":
        cap = t.value("cbuae.early_settlement_fee_cap", on)
        result = {"outstanding": args.outstanding,
                  "max_fee": t.money(min(args.outstanding * cap["rate"], cap["max_aed"]))}
        used = ["cbuae.early_settlement_fee_cap"]
    else:
        used, records, warnings = t.rule_command(args.id, on)
        t.emit({"rule": args.id}, used, on, args.format, None, warnings, records=records)
        return 0
    t.emit(result, used, on, args.format, help_needed, warnings, not_covered)
    return 0


if __name__ == "__main__":
    t.run(main)
