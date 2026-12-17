#!/usr/bin/env python3
"""Notice periods and eviction grounds of Dubai's tenancy law (Law 26/2007 as amended by Law 33/2008).

  python3 notices.py eviction --reason sale --lease-end 2027-06-30 --notice-date 2026-05-01 --served-by notary
  python3 notices.py unpaid-rent --notice-date 2026-12-01
  python3 notices.py change-terms --lease-end 2027-03-31 --notice-date 2026-12-20
  python3 notices.py grounds [--when during|expiry]
  python3 notices.py topic renewal|deposit|sale|relet|termination|shared-housing
  python3 notices.py rule rent.eviction_notice
  python3 notices.py list

Global options before the command: --on YYYY-MM-DD, --format json|text.
Reads only this skill's data/rules.json. No network, writes nothing.
Source: Taza (https://taza.ae), dubai-property-skills. Code MIT, data CC BY 4.0.
"""
import argparse
import calendar
import datetime as dt
import os
import sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import taza_rules as t  # noqa: E402

RDC = "the Rental Disputes Center (https://rdc.gov.ae/en/)"
HELP_EVICTION = [
    "Only %s can order an eviction; a notice alone does not end the tenancy. A tenant who disputes the notice, "
    "or a landlord whose tenant will not leave, files a case there." % RDC,
    "Whether the facts meet a ground (own use with no other suitable property, a genuine sale, a Municipality "
    "report) is for the Center to decide; for a contested case, a lawyer.",
]
SERVICE_OK = {"notary", "registered-mail"}
REASONS = {"demolition": "a", "maintenance": "b", "own-use": "c", "sale": "d"}
TOPICS = {
    "renewal": ["tenancy.auto_renewal", "rent.change_notice"],
    "deposit": ["tenancy.security_deposit"],
    "sale": ["tenancy.sale_keeps_lease", "tenancy.eviction_at_expiry_grounds", "rent.eviction_notice"],
    "relet": ["tenancy.relet_after_own_use"],
    "termination": ["tenancy.no_unilateral_termination", "tenancy.eviction_during_term"],
    "shared-housing": ["shared_housing.law4_2026"],
}


def months_before(d, n):
    y, m = divmod(d.month - 1 - n, 12)
    y, m = d.year + y, m + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def eviction(reason, lease_end, notice_date, served_by, eviction_date, on):
    end = t.parse_date(lease_end, "--lease-end")
    sent = t.parse_date(notice_date, "--notice-date")
    evict = t.parse_date(eviction_date, "--eviction-date") if eviction_date else end
    if evict < end:
        raise ValueError("these grounds apply on expiry: the eviction date cannot be before the lease ends")
    months = t.value("rent.eviction_notice", on)
    latest = months_before(evict, months)
    issues = []
    if sent > latest:
        issues.append("Notice too late: for eviction on %s it had to be served by %s (%d months before)."
                      % (evict, latest, months))
    if served_by not in SERVICE_OK:
        issues.append("Served by %s: the law asks for a notary public or registered mail for this notice." % served_by)
    ground = REASONS[reason]
    text = next(g["text"] for g in t.value("tenancy.eviction_at_expiry_grounds", on) if g["ground"] == ground)
    res = {"reason": reason, "ground": "art. 25(2)(%s): %s" % (ground, text), "lease_end": str(end),
           "eviction_date": str(evict), "notice_served": str(sent), "served_by": served_by,
           "latest_notice_date": str(latest), "notice_valid_on_its_face": not issues}
    if issues:
        res["issues"] = issues
    used = ["rent.eviction_notice", "tenancy.eviction_at_expiry_grounds"]
    if reason == "own-use":
        used.append("tenancy.relet_after_own_use")
    if reason == "sale":
        used.append("tenancy.sale_keeps_lease")
    return res, used


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    p.add_argument("--on", help="date YYYY-MM-DD, default today")
    p.add_argument("--format", default="json", choices=["json", "text"])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("eviction", help="eviction when the lease ends: 12 months' notice")
    a.add_argument("--reason", required=True, choices=sorted(REASONS))
    a.add_argument("--lease-end", required=True)
    a.add_argument("--notice-date", required=True, help="date the notice was served")
    a.add_argument("--served-by", required=True,
                   choices=["notary", "registered-mail", "email", "hand", "whatsapp", "sms", "courier", "other"])
    a.add_argument("--eviction-date", help="date asked for in the notice, default the lease end")
    a = sub.add_parser("unpaid-rent", help="earliest date to seek eviction for unpaid rent")
    a.add_argument("--notice-date", required=True, help="date the notice asking for payment was served")
    a = sub.add_parser("change-terms", help="90-day notice to change the rent or terms at renewal")
    a.add_argument("--lease-end", required=True)
    a.add_argument("--notice-date", required=True)
    a = sub.add_parser("grounds")
    a.add_argument("--when", choices=["during", "expiry"], help="before the lease ends, or on expiry")
    a = sub.add_parser("topic")
    a.add_argument("name", choices=sorted(TOPICS))
    a = sub.add_parser("rule")
    a.add_argument("id")
    sub.add_parser("list")
    args = p.parse_args(argv)
    if args.on:
        t.parse_date(args.on, "--on")
    on = args.on or t.today()
    warnings, help_needed = [], HELP_EVICTION
    if args.cmd == "list":
        return t.emit({"rules": t.rule_ids()}, [], on, args.format)
    if args.cmd == "eviction":
        result, used = eviction(args.reason, args.lease_end, args.notice_date, args.served_by, args.eviction_date, on)
    elif args.cmd == "unpaid-rent":
        sent = t.parse_date(args.notice_date, "--notice-date")
        g = next(x for x in t.value("tenancy.eviction_during_term", on) if x["ground"] == "a")
        result = {"notice_served": str(sent), "days": g["days_after_notice"],
                  "thirty_days_end_on": str(sent + dt.timedelta(days=g["days_after_notice"])),
                  "may_apply_if_still_unpaid_after": str(sent + dt.timedelta(days=g["days_after_notice"])),
                  "ground": "art. 25(1)(a): " + g["text"],
                  "how": "The notice asking for payment is served through a notary public or by registered mail; "
                         "if the rent is still unpaid 30 days later, the landlord may file with the Rental Disputes Center."}
        used = ["tenancy.eviction_during_term"]
    elif args.cmd == "change-terms":
        end, sent = t.parse_date(args.lease_end, "--lease-end"), t.parse_date(args.notice_date, "--notice-date")
        need = t.value("rent.change_notice", on)
        days = (end - sent).days
        result = {"lease_end": str(end), "notice_served": str(sent), "days_before_expiry": days,
                  "required_days": need, "in_time": days >= need,
                  "latest_notice_date": str(end - dt.timedelta(days=need))}
        used = ["rent.change_notice", "tenancy.auto_renewal"]
        help_needed = ["For how much the rent may rise, use the dubai-rent-increase skill. Disputes: %s." % RDC]
    elif args.cmd == "grounds":
        used = []
        if args.when in (None, "during"):
            used.append("tenancy.eviction_during_term")
        if args.when in (None, "expiry"):
            used += ["tenancy.eviction_at_expiry_grounds", "rent.eviction_notice"]
        result = {"grounds": used}
    elif args.cmd == "topic":
        used = TOPICS[args.name]
        result = {"topic": args.name}
        if args.name == "shared-housing":
            warnings.append("Law No. 4 of 2026 is read from an official news release; its gazette text and the "
                            "Municipality's occupancy limits are not in this skill.")
    else:
        used, records, warnings = t.rule_command(args.id, on)
        return t.emit({"rule": args.id}, used, on, args.format, help_needed, warnings, records=records) and 0
    t.emit(result, used, on, args.format, help_needed, warnings)
    return 0


if __name__ == "__main__":
    t.run(main)
