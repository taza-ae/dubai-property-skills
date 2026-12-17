#!/usr/bin/env python3
"""Read an official Dubai Land Department open-data file that the user has downloaded.

  python3 dld_data.py inspect transactions.csv.gz
  python3 dld_data.py summary transactions.csv --by area --from 2026-01-01 --to 2026-06-30 [--usage Residential]
  python3 dld_data.py summary rent_contracts.csv --by rooms
  python3 dld_data.py decode procedure 11
  python3 dld_data.py codes            (lists the code lists)

Works on the transactions and rent_contracts files of the Dubai Data portal (data.dubai) and on the
"Download as CSV" exports of the DLD website's Real Estate Data page, .csv or .csv.gz.
It groups only by area, rooms, property type, usage, registration type or month; never by building or project.
Groups with fewer than 30 records are pooled. Reads the given local file and this skill's data/ folder.
No network, writes nothing. Source: Taza (https://taza.ae), dubai-property-skills. Code MIT, data CC BY 4.0.
DLD data stay under the Dubai Data portal's open data licence; credit the Dubai Land Department.
"""
import argparse
import csv
import gzip
import io
import json
import os
import statistics
import sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import taza_rules as t  # noqa: E402

MIN_GROUP = 30
CODE_DIR = os.path.join(t.DATA_DIR, "codes")
SCHEMA_DIR = os.path.join(t.DATA_DIR, "schema")
csv.field_size_limit(10 ** 7)

# Column names of the DLD website exports, as read from the table headers of
# https://dubailand.gov.ae/en/open-data/real-estate-data/ on 2026-12-17.
SITE_TX = ["Transaction Number", "Transaction Date", "Transaction Type", "Transaction sub type", "Registration type",
           "Is Free Hold?", "Usage", "Area", "Property Type", "Property Sub Type", "Amount", "Transaction Size (sq.m)",
           "Property Size (sq.m)", "Room(s)", "Parking", "Nearest Metro", "Nearest Mall", "Nearest Landmark",
           "No. of Buyer", "No. of Seller", "Master Project", "Project"]
SITE_RENT = ["Registration Date", "Start Date", "End Date", "Version", "Area", "Contract Amount", "Annual Amount",
             "Is Free Hold?", "Property Size (sq.m)", "Property Type", "Property Sub Type", "Number of Rooms", "Usage",
             "Nearest Metro", "Nearest Mall", "Nearest Landmark", "Parking", "No of Units", "Master Project", "Project"]

# canonical field -> column in each format
MAP = {
    "portal_transactions": {"date": "instance_date", "price": "actual_worth", "area": "area_name_en",
                            "rooms": "rooms_en", "property_type": "property_type_en", "usage": "property_usage_en",
                            "registration": "reg_type_en", "procedure_id": "procedure_id", "group_id": "trans_group_id",
                            "procedure_name": "procedure_name_en"},
    "portal_rent_contracts": {"date": "contract_start_date", "price": "annual_amount", "area": "area_name_en",
                              "rooms": "ejari_property_sub_type_en", "property_type": "ejari_property_type_en",
                              "usage": "property_usage_en", "registration": "contract_reg_type_en",
                              "contract": "contract_id", "units": "no_of_prop"},
    "site_transactions": {"date": "Transaction Date", "price": "Amount", "area": "Area", "rooms": "Room(s)",
                          "property_type": "Property Type", "usage": "Usage", "registration": "Registration type",
                          "group_name": "Transaction Type", "procedure_name": "Transaction sub type"},
    "site_rents": {"date": "Start Date", "price": "Annual Amount", "area": "Area", "rooms": "Number of Rooms",
                   "property_type": "Property Type", "usage": "Usage", "registration": "Version",
                   "units": "No of Units"},
}
BY = {"area": "area", "rooms": "rooms", "type": "property_type", "usage": "usage", "registration": "registration",
      "month": "month"}
NOTES = {
    "transactions": [
        "actual_worth is filled for every procedure, gifts and mortgages too; it is a sale price only for the "
        "procedures marked is_sale_price = 1 in codes/procedure.csv. summary keeps only those.",
        "Lease-to-own registrations (procedures 107, 110, 361, 371, 715, 814) are filed under both Sales and "
        "Mortgages: count one of them. They are not sale prices and summary leaves them out.",
        "A few dates carry Hijri years such as 1416; summary skips years before 1900.",
        "Building and project names are the developer's names and may name private parties; this skill never groups by them.",
    ],
    "rent_contracts": [
        "A contract with several properties has one row per property: the key is contract_id + line_number, and "
        "annual_amount is the contract's. summary counts each contract once and uses only contracts of one property.",
        "Some contracts start in years far ahead (up to 2205): data-entry errors; filter with --from and --to.",
        "contract_reg_type tells new contracts from renewals; renewals are capped by Decree 43/2013, new ones are not.",
    ],
}


def open_csv(path):
    if not os.path.isfile(path):
        raise ValueError("no such file: %s (this skill reads a file you downloaded; it does not download)" % path)
    raw = open(path, "rb")
    head = raw.read(2)
    raw.seek(0)
    stream = gzip.open(raw) if head == b"\x1f\x8b" else raw
    return csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig", newline=""))


def detect(header):
    h = set(header)
    if {"transaction_id", "procedure_id", "actual_worth"} <= h:
        return "portal_transactions", "transactions"
    if {"contract_id", "annual_amount", "contract_start_date"} <= h:
        return "portal_rent_contracts", "rent_contracts"
    if {"Transaction Number", "Transaction Date", "Amount"} <= h:
        return "site_transactions", "transactions"
    if {"Registration Date", "Annual Amount", "Start Date"} <= h:
        return "site_rents", "rent_contracts"
    raise ValueError("not a DLD transactions or rent contracts file this skill knows; header starts %s" % list(header)[:6])


def codes(name):
    p = os.path.join(CODE_DIR, name + ".csv")
    if not os.path.exists(p):
        raise ValueError("no code list %s; run the codes command" % name)
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def sale_procedures():
    rows = codes("procedure")
    return ({r["id"] for r in rows if r["is_sale_price"] == "1"},
            {r["name_en"].strip() for r in rows if r["is_sale_price"] == "1"})


def schema_check(kind, fmt, header):
    if not fmt.startswith("portal_"):
        expected = SITE_TX if kind == "transactions" else SITE_RENT
        note = "compared with the DLD website's table header (the download itself was not read by us)"
    else:
        s = json.load(open(os.path.join(SCHEMA_DIR, kind + ".json"), encoding="utf-8"))
        expected = [f["name"] for f in s["fields"]]
        note = "compared with the Frictionless schema of dubai-property-codes"
    return {"missing_columns": [c for c in expected if c not in header],
            "extra_columns": [c for c in header if c not in expected], "how": note}


def year_ok(d):
    try:
        return 1900 <= int(d[:4]) <= 2100
    except ValueError:
        return False


def norm_date(d):
    d = (d or "").strip()[:10]
    if len(d) == 10 and d[2] == "-" and d[5] == "-":          # dd-mm-yyyy (website export)
        d = d[6:] + "-" + d[3:5] + "-" + d[:2]
    return d


def inspect(path):
    rd = open_csv(path)
    fmt, kind = detect(rd.fieldnames)
    m = MAP[fmt]
    n, dates, bad_years, groups = 0, [], 0, {}
    for row in rd:
        n += 1
        d = norm_date(row.get(m["date"]))
        if year_ok(d):
            dates.append(d)
        elif d:
            bad_years += 1
        g = row.get(m.get("group_name") or m.get("group_id") or m["registration"], "")
        groups[g] = groups.get(g, 0) + 1
    return {"file": os.path.basename(path), "format": fmt, "register": kind, "rows": n,
            "first_date": min(dates) if dates else None, "last_date": max(dates) if dates else None,
            "rows_with_odd_years": bad_years, "rows_by_" + (m.get("group_name") or m.get("group_id") or m["registration"]): groups,
            "columns": schema_check(kind, fmt, rd.fieldnames), "watch_for": NOTES[kind]}


def summary(path, by, date_from, date_to, usage, include_all):
    rd = open_csv(path)
    fmt, kind = detect(rd.fieldnames)
    m = MAP[fmt]
    sale_ids, sale_names = sale_procedures()
    seen_contracts = set()
    vals, kept, dropped = {}, 0, {"not_a_sale_price": 0, "outside_dates": 0, "no_price": 0, "other_usage": 0,
                                  "multi_property_or_repeat_row": 0}
    for row in rd:
        d = norm_date(row.get(m["date"]))
        if not year_ok(d) or (date_from and d < date_from) or (date_to and d > date_to):
            dropped["outside_dates"] += 1
            continue
        if usage and (row.get(m["usage"]) or "").strip().lower() != usage.lower():
            dropped["other_usage"] += 1
            continue
        if kind == "transactions" and not include_all:
            if fmt == "portal_transactions":
                ok = row.get("procedure_id", "").split(".")[0] in sale_ids and row.get("trans_group_id", "").startswith("1")
            else:
                ok = (row.get("Transaction Type", "").strip() == "Sales"
                      and row.get("Transaction sub type", "").strip() in sale_names)
            if not ok:
                dropped["not_a_sale_price"] += 1
                continue
        if kind == "rent_contracts":
            key = row.get("contract_id")
            units = (row.get(m["units"]) or "1").split(".")[0]
            if units not in ("1", "") or (key and key in seen_contracts):
                dropped["multi_property_or_repeat_row"] += 1
                continue
            if key:
                seen_contracts.add(key)
        try:
            price = float((row.get(m["price"]) or "").replace(",", ""))
        except ValueError:
            price = 0
        if price <= 0:
            dropped["no_price"] += 1
            continue
        g = d[:7] if by == "month" else ((row.get(m[BY[by]]) or "").strip() or "(empty)")
        vals.setdefault(g, []).append(price)
        kept += 1
    out, pooled = [], []
    for g, v in sorted(vals.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        if len(v) < MIN_GROUP:
            pooled += v
            continue
        out.append(_stats(g, v))
    if pooled:
        out.append(_stats("(groups under %d records, pooled)" % MIN_GROUP, pooled) if len(pooled) >= MIN_GROUP
                   else {"group": "(groups under %d records, pooled)" % MIN_GROUP, "records": len(pooled),
                         "note": "too few records to show a median"})
    what = "sale price, AED" if kind == "transactions" else "yearly rent, AED"
    return {"file": os.path.basename(path), "format": fmt, "measure": what, "by": by, "records_used": kept,
            "records_left_out": dropped, "groups": out}


def _stats(g, v):
    v = sorted(v)
    q = statistics.quantiles(v, n=4) if len(v) >= 4 else [v[0], statistics.median(v), v[-1]]
    return {"group": g, "records": len(v), "median": round(statistics.median(v)), "q1": round(q[0]), "q3": round(q[2])}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    p.add_argument("--format", default="json", choices=["json", "text"])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("inspect")
    a.add_argument("file")
    a = sub.add_parser("summary")
    a.add_argument("file")
    a.add_argument("--by", default="area", choices=sorted(BY))
    a.add_argument("--from", dest="date_from")
    a.add_argument("--to", dest="date_to")
    a.add_argument("--usage", help="e.g. Residential")
    a.add_argument("--all-procedures", action="store_true", help="transactions: keep every procedure, not only sale prices")
    a = sub.add_parser("decode")
    a.add_argument("list")
    a.add_argument("id")
    sub.add_parser("codes")
    args = p.parse_args(argv)
    on = t.today()
    for opt in ("date_from", "date_to"):
        if getattr(args, opt, None):
            t.parse_date(getattr(args, opt), "--" + opt.split("_")[1])
    help_needed = None
    if args.cmd == "inspect":
        result = inspect(args.file)
    elif args.cmd == "summary":
        result = summary(args.file, args.by, args.date_from, args.date_to, args.usage, args.all_procedures)
        result["reading"] = ("Medians and quartiles of what the file holds, after the filters listed. They describe "
                             "registered deals, not a valuation of any one home.")
    elif args.cmd == "decode":
        rows = [r for r in codes(args.list) if r.get("id", r.get("name_en")) == args.id]
        if not rows:
            raise ValueError("id %s is not in the %s list" % (args.id, args.list))
        result = {"list": args.list, "id": args.id, "entries": rows}
    else:
        result = {"code_lists": sorted(f[:-4] for f in os.listdir(CODE_DIR) if f.endswith(".csv"))}
    result["data_source"] = t.DATA["sources"]["dld_real_estate_data"]["url"]
    result["code_lists_from"] = "https://github.com/taza-ae/dubai-property-codes"
    result["data_credit"] = "Dubai Land Department, under the Dubai Data portal's open data licence"
    t.emit(result, [], on, args.format, help_needed)
    return 0


if __name__ == "__main__":
    t.run(main)
