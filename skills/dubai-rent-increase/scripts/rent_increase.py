#!/usr/bin/env python3
"""The largest rent increase a Dubai landlord may ask at renewal (Decree 43/2013), from cited rules.

  python3 rent_increase.py check --current 90000 --index 110000 [--proposed 99000] [--lease-end 2027-03-31 --notice-date 2026-12-20]
  python3 rent_increase.py bands
  python3 rent_increase.py rule rent.two_year_freeze
  python3 rent_increase.py list

--index is the average rent of similar units shown by the official DLD Rental Index calculator for this
home and contract end date. The script never estimates it.
Global options before the command: --on YYYY-MM-DD, --format json|text.
Reads only this skill's data/rules.json. No network, writes nothing.
Source: Taza (https://taza.ae), dubai-property-skills. Code MIT, data CC BY 4.0.
"""
import argparse
import os
import sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import taza_rules as t  # noqa: E402

HELP = [
    "If landlord and tenant do not agree, either can file a case with the Rental Disputes Center "
    "(https://rdc.gov.ae/en/), which may fix a fair rent (Law 26/2007 art. 13).",
    "A lease with its own clause on rent changes, a commercial lease or a free-zone authority with its own rules: a lawyer.",
]


def band_for(gap, on):
    """Maximum increase in percent for a gap in percent. A gap between two whole-number bands
    (such as 10.5) is read as above the lower edge (5% for 10.5), as the upstream record explains."""
    increase = 0
    for b in t.value("rent.increase_cap", on):
        if "gap_gt" in b:
            if gap > b["gap_gt"]:
                increase = b["max_increase"]
        elif "gap_min" in b:
            if b["gap_min"] - 1 < gap <= b["gap_max"]:
                increase = b["max_increase"]
    return increase


def check(current, index, proposed, lease_end, notice_date, on):
    if current <= 0 or index <= 0:
        raise ValueError("--current and --index must be positive yearly rents in AED")
    gap = (index - current) / index * 100
    inc = band_for(gap, on)
    max_rent = t.money(current * (1 + inc / 100))
    res = {"current_rent": current, "index_average": index, "gap_pct": t.money(gap),
           "max_increase_pct": inc, "max_new_rent": max_rent,
           "max_increase_aed": t.money(max_rent - current)}
    warnings = []
    for edge in (10, 20, 30, 40):
        if edge < gap < edge + 1:
            warnings.append("The gap of %.2f%% falls between the decree's whole-number bands (up to %d%%; from %d%%). "
                            "This skill reads it as above %d%%, as the dubai-property-rules record does; the DLD Rental "
                            "Index calculator gives the official answer for a real case." % (gap, edge, edge + 1, edge))
    if gap <= 0:
        res["reading"] = "The rent is at or above the index average: no increase is allowed at renewal."
    if proposed is not None:
        res["proposed_rent"] = proposed
        res["proposed_within_cap"] = proposed <= max_rent + 0.005
        if proposed > max_rent + 0.005:
            res["proposed_over_cap_by"] = t.money(proposed - max_rent)
    if lease_end or notice_date:
        if not (lease_end and notice_date):
            raise ValueError("give both --lease-end and --notice-date to check the notice")
        end, sent = t.parse_date(lease_end, "--lease-end"), t.parse_date(notice_date, "--notice-date")
        need = t.value("rent.change_notice", on)
        days = (end - sent).days
        res["notice_days_before_expiry"] = days
        res["notice_required_days"] = need
        res["notice_in_time"] = days >= need
        if days < need:
            warnings.append("The notice came %d days before expiry; the law asks for at least %d unless the lease "
                            "says otherwise. A late notice may not bind the tenant for this renewal; if the two disagree, the "
                            "Rental Disputes Center decides." % (days, need))
    return res, warnings


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    p.add_argument("--on", help="date YYYY-MM-DD, default today")
    p.add_argument("--format", default="json", choices=["json", "text"])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("check")
    a.add_argument("--current", type=float, required=True, help="yearly rent now, AED")
    a.add_argument("--index", type=float, required=True, help="average rent of similar units from the DLD Rental Index, AED a year")
    a.add_argument("--proposed", type=float, help="the new yearly rent the landlord asks")
    a.add_argument("--lease-end", help="lease expiry date YYYY-MM-DD")
    a.add_argument("--notice-date", help="date the landlord's notice of the increase was received YYYY-MM-DD")
    sub.add_parser("bands")
    a = sub.add_parser("rule")
    a.add_argument("id")
    sub.add_parser("list")
    args = p.parse_args(argv)
    if args.on:
        t.parse_date(args.on, "--on")
    on = args.on or t.today()
    if on < "2013-12-18" and args.cmd in ("check", "bands"):
        raise ValueError("Decree 43/2013 applies from 2013-12-18; this skill has no rent cap for earlier dates")
    warnings, used = [], []
    if args.cmd == "list":
        return t.emit({"rules": t.rule_ids()}, [], on, args.format)
    if args.cmd == "check":
        result, warnings = check(args.current, args.index, args.proposed, args.lease_end, args.notice_date, on)
        used = ["rent.increase_cap", "rent.change_notice"]
        result["index_source"] = t.DATA["sources"]["dld_rental_index"]["url"]
    elif args.cmd == "bands":
        result = {"bands": t.value("rent.increase_cap", on)}
        used = ["rent.increase_cap"]
    else:
        used, records, warnings = t.rule_command(args.id, on)
        return t.emit({"rule": args.id}, used, on, args.format, HELP, warnings, records=records) and 0
    t.emit(result, used, on, args.format, HELP, warnings)
    return 0


if __name__ == "__main__":
    t.run(main)
