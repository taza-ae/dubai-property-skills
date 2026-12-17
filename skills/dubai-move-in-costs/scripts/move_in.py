#!/usr/bin/env python3
"""What renting a home in Dubai costs at move-in and each month, from cited official tariffs.

  python3 move_in.py move-in --rent 85000 --home flat [--ejari online|trustee_centre] [--meter small|large]
                     [--deposit 4250] [--agency-fee 4250]
  python3 move_in.py monthly --kwh 900 --water-m3 12 [--rent 85000] [--network public_network] [--no-meter-charges]
  python3 move_in.py rule dewa.move_in_security_deposit
  python3 move_in.py list

--deposit and --agency-fee are amounts the user agreed with the landlord or agent; the law sets neither,
and the script shows them as the user's own figures.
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

GALLONS_PER_M3 = 219.969
NOT_COVERED = [
    "agency commission and the landlord's security deposit amount (set by agreement; pass them with --agency-fee and --deposit)",
    "district cooling (Empower, Emicool and others price per building; only what a bill may contain is regulated)",
    "gas, internet, moving, furniture and service charges paid by the owner",
]


def _bands(qty, slabs):
    lines, lower = [], 0.0
    for s in slabs:
        rate = s.get("aed_per_kwh", s.get("aed_per_unit"))
        upper = s.get("up_to_kwh", s.get("up_to"))
        top = qty if upper is None else min(qty, upper)
        used = max(0.0, top - lower)
        lines.append({"label": "slab %s to %s at %s" % (t._fmt(lower), "above" if upper is None else t._fmt(upper), rate),
                      "quantity": round(used, 6), "amount": t.money(used * rate)})
        if upper is None or qty <= upper:
            break
        lower = upper
    return lines


def dewa_bill(kwh, water_m3, on, meter_charges=True, notes=None):
    if kwh < 0 or water_m3 < 0:
        raise ValueError("consumption cannot be negative")
    vat = t.value("dewa.vat", on)
    e = _bands(float(kwh), t.value("dewa.electricity_slabs", on))
    fs = t.value("dewa.electricity_fuel_surcharge", on)
    e.append({"label": "electricity fuel surcharge", "quantity": kwh, "amount": t.money(kwh * fs)})
    slabs = t.rule("dewa.water_slabs", on)
    qty = float(water_m3) if slabs.get("measure") == "m3" else float(water_m3) * GALLONS_PER_M3
    w = _bands(qty, slabs["value"])
    w.append({"label": "water fuel surcharge", "quantity": round(qty, 6),
              "amount": t.money(qty * t.value("dewa.water_fuel_surcharge", on))})
    if meter_charges:
        try:
            t.rule("dewa.electricity_meter_service_charge", on)
        except KeyError:
            meter_charges = False
            if notes is not None:
                notes.append("No meter service charge record is in force on this date; none added.")
    if meter_charges:
        e.append({"label": "electricity meter service charge", "quantity": 1,
                  "amount": t.value("dewa.electricity_meter_service_charge", on)["type_1"]})
        w.append({"label": "water meter service charge", "quantity": 1,
                  "amount": t.value("dewa.water_meter_service_charge", on)["type_1"]})
    sub = t.money(sum(x["amount"] for x in e + w))
    v = t.money(sub * vat)
    return {"electricity": e, "water": w, "subtotal": sub, "vat": v, "total": t.money(sub + v)}


def move_in(rent, home, ejari, meter, deposit, agency_fee, on):
    if rent <= 0:
        raise ValueError("--rent is the yearly rent in AED and must be positive")
    lines = []
    ej = t.value("ejari.registration_fee", on)[ejari]
    lines.append({"label": "Ejari registration (%s)" % ejari.replace("_", " "), "amount": ej["total"], "kind": "official fee"})
    dep = t.value("dewa.move_in_security_deposit", on)[home]
    lines.append({"label": "DEWA security deposit (refundable)", "amount": dep, "kind": "official deposit"})
    act = t.value("dewa.move_in_activation", on)
    a = act["small_meters" if meter == "small" else "large_meters"] + act["registration"] + act["knowledge"] + act["innovation"]
    lines.append({"label": "DEWA activation (%s meters, with registration, knowledge, innovation)" % meter,
                  "amount": a, "kind": "official fee"})
    if deposit is not None:
        lines.append({"label": "Security deposit to the landlord (your figure)", "amount": deposit, "kind": "agreed"})
    if agency_fee is not None:
        lines.append({"label": "Agency fee (your figure)", "amount": agency_fee, "kind": "agreed"})
    hf = t.value("dm.housing_fee", on)
    official = t.money(sum(l["amount"] for l in lines if l["kind"] != "agreed"))
    refundable = t.money(sum(l["amount"] for l in lines if "deposit" in l["label"].lower()))
    return {"yearly_rent": rent, "home": home, "lines": lines, "total_before_keys": t.money(sum(l["amount"] for l in lines)),
            "of_which_official": official, "of_which_refundable_deposits": refundable,
            "housing_fee_monthly": t.money(rent * hf / 12), "housing_fee_yearly": t.money(rent * hf),
            "housing_fee_note": "Added by DEWA to each monthly bill, not paid at move-in."}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    p.add_argument("--on", help="date YYYY-MM-DD, default today")
    p.add_argument("--format", default="json", choices=["json", "text"])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("move-in")
    a.add_argument("--rent", type=float, required=True, help="yearly rent, AED")
    a.add_argument("--home", required=True, choices=["flat", "villa"])
    a.add_argument("--ejari", default="online", choices=["online", "trustee_centre"])
    a.add_argument("--meter", default="small", choices=["small", "large"])
    a.add_argument("--deposit", type=float, help="security deposit agreed with the landlord, AED")
    a.add_argument("--agency-fee", type=float, help="agency fee agreed, AED")
    a = sub.add_parser("monthly")
    a.add_argument("--kwh", type=float, required=True)
    a.add_argument("--water-m3", type=float, required=True)
    a.add_argument("--rent", type=float, help="yearly rent, AED, for the housing fee")
    a.add_argument("--network", default="public_network",
                   choices=["public_network", "private_network_dm", "private_network_other"])
    a.add_argument("--no-meter-charges", action="store_true")
    a = sub.add_parser("rule")
    a.add_argument("id")
    sub.add_parser("list")
    args = p.parse_args(argv)
    if args.on:
        t.parse_date(args.on, "--on")
    on = args.on or t.today()
    warnings = []
    if args.cmd == "list":
        return t.emit({"rules": t.rule_ids()}, [], on, args.format)
    if args.cmd == "move-in":
        result = move_in(args.rent, args.home, args.ejari, args.meter, args.deposit, args.agency_fee, on)
        used = ["ejari.registration_fee", "dewa.move_in_security_deposit", "dewa.move_in_activation", "dm.housing_fee",
                "tenancy.security_deposit"]
        if args.deposit is None:
            warnings.append("No landlord deposit given: the law sets no amount, so the script adds none. Ask for the figure in the lease.")
    elif args.cmd == "monthly":
        bill = dewa_bill(args.kwh, args.water_m3, on, not args.no_meter_charges, warnings)
        gallons = args.water_m3 * GALLONS_PER_M3
        sew = t.money(gallons * t.value("dm.sewerage_fee", on)[args.network])
        result = {"dewa": bill, "sewerage_fee": sew}
        total = bill["total"] + sew
        used = ["dewa.electricity_slabs", "dewa.electricity_fuel_surcharge", "dewa.water_slabs",
                "dewa.water_fuel_surcharge", "dewa.vat", "dm.sewerage_fee", "dm.sewerage_gallon"]
        if not args.no_meter_charges and not any("meter service" in w for w in warnings):
            used += ["dewa.electricity_meter_service_charge", "dewa.water_meter_service_charge"]
        if args.rent:
            hf = t.money(args.rent * t.value("dm.housing_fee", on) / 12)
            result["housing_fee"] = hf
            total += hf
            used.append("dm.housing_fee")
        result["total_month"] = t.money(total)
        warnings.append("The DEWA fuel surcharge changes over time; the record in force on the date is used.")
    else:
        used, records, warnings = t.rule_command(args.id, on)
        return t.emit({"rule": args.id}, used, on, args.format, None, warnings, records=records) and 0
    t.emit(result, used, on, args.format, None, warnings, NOT_COVERED)
    return 0


if __name__ == "__main__":
    t.run(main)
