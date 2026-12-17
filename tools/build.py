"""Build each skill's data from data/ and copy the shared helper into each skill.

  python3 tools/build.py          write skills/*/data and skills/*/scripts/taza_rules.py
  python3 tools/build.py --check  fail if anything written would differ (CI runs this)

data/upstream/ holds copies of the live taza-ae repositories (see data/upstream/VERSIONS.json);
data/extra.json holds records added here. Standard library only; no network.
"""
import csv
import datetime as dt
import io
import json
import os
import shutil
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
UP = os.path.join(ROOT, "data", "upstream")

SKILLS = {
    "dubai-buying-costs": [
        "dld.transfer_fee", "dld.oqood_fee", "dld.oqood_registration_deadline", "dld.title_deed_fee", "dld.map_fee",
        "dld.knowledge_fee", "dld.innovation_fee", "dld.trustee_fee_sale", "uae.vat_rate",
        "dld.mortgage_registration_fee", "dld.trustee_fee_mortgage", "dld.mortgage_release_fee",
        "cbuae.ltv", "cbuae.tenor_max", "cbuae.dbr_max", "cbuae.income_multiple_max", "cbuae.down_payment_source",
        "cbuae.early_settlement_fee_cap", "golden_visa.property_threshold", "golden_visa.validity", "golden_visa.fees"],
    "dubai-rent-increase": [
        "rent.increase_cap", "rent.change_notice", "rent.two_year_freeze", "ejari.registration_fee"],
    "dubai-tenancy-notices": [
        "rent.change_notice", "rent.eviction_notice", "tenancy.eviction_during_term", "tenancy.eviction_at_expiry_grounds",
        "tenancy.relet_after_own_use", "tenancy.auto_renewal", "tenancy.no_unilateral_termination",
        "tenancy.sale_keeps_lease", "tenancy.security_deposit", "rent.two_year_freeze", "shared_housing.law4_2026"],
    "dubai-move-in-costs": [
        "ejari.registration_fee", "dewa.move_in_security_deposit", "dewa.move_in_activation", "dm.housing_fee",
        "tenancy.security_deposit", "dewa.electricity_slabs", "dewa.electricity_fuel_surcharge",
        "dewa.water_slabs", "dewa.water_fuel_surcharge", "dewa.electricity_meter_service_charge",
        "dewa.water_meter_service_charge", "dewa.vat", "dm.sewerage_fee", "dm.sewerage_gallon"],
    "dubai-dld-open-data": [],
}
# extra sources a skill cites without a rule
SKILL_SOURCES = {
    "dubai-rent-increase": ["dld_rental_index", "rdc"],
    "dubai-tenancy-notices": ["rdc"],
    "dubai-dld-open-data": ["dld_real_estate_data"],
}
CODES = ["procedure.csv", "trans_group.csv", "reg_type.csv", "rooms.csv", "property_type.csv", "property_sub_type.csv",
         "property_usage.csv", "contract_reg_type.csv", "ejari_property_type.csv", "ejari_property_sub_type.csv",
         "ejari_bus_property_type.csv", "tenant_type.csv", "is_free_hold.csv", "has_parking.csv"]
SCHEMAS = ["transactions.json", "rent_contracts.json"]


def _next_day(d):
    return (dt.date.fromisoformat(d) + dt.timedelta(days=1)).isoformat()


def merged():
    rules, sources, origin = [], {}, {}
    plan = [("property-rules.json", "inclusive", "dubai-property-rules"),
            ("running-costs.json", "exclusive", "dubai-home-running-costs")]
    for name, end, repo in plan:
        d = json.load(open(os.path.join(UP, name), encoding="utf-8"))
        for r in d["rules"]:
            r = dict(r)
            to = r.get("effective_to")
            r["_until"] = (_next_day(to) if end == "inclusive" else to) if to else None
            r["_from_repo"] = "taza-ae/" + repo
            rules.append(r)
        sources.update(d["sources"])
    x = json.load(open(os.path.join(ROOT, "data", "extra.json"), encoding="utf-8"))
    for r in x["rules"]:
        r = dict(r)
        r["_until"] = r.get("effective_to")
        r["_from_repo"] = "this repository (data/extra.json)"
        rules.append(r)
    sources.update(x["sources"])
    return rules, sources


def outputs():
    rules, sources = merged()
    out = {}
    ids = {r["id"] for r in rules}
    for skill, want in SKILLS.items():
        missing = [w for w in want if w not in ids]
        if missing:
            raise SystemExit("%s: missing rules %s" % (skill, missing))
        sel = [r for r in rules if r["id"] in want]
        src_ids = sorted({s["id"] for r in sel for s in r["sources"]} | set(SKILL_SOURCES.get(skill, [])))
        for s in src_ids:
            if s not in sources:
                raise SystemExit("%s: missing source %s" % (skill, s))
        doc = {"about": "Rules used by the %s skill, copied from the files in data/ by tools/build.py. Do not edit here." % skill,
               "credit": "Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0",
               "rules": sel, "sources": {s: sources[s] for s in src_ids}}
        out["skills/%s/data/rules.json" % skill] = (json.dumps(doc, indent=1, ensure_ascii=False) + "\n").encode()
        out["skills/%s/scripts/taza_rules.py" % skill] = open(os.path.join(ROOT, "lib", "taza_rules.py"), "rb").read()
    for c in CODES:
        out["skills/dubai-dld-open-data/data/codes/" + c] = open(os.path.join(UP, "codes", c), "rb").read()
    for s in SCHEMAS:
        out["skills/dubai-dld-open-data/data/schema/" + s] = open(os.path.join(UP, "schema", s), "rb").read()
    out["data/rules.json"] = (json.dumps({"about": "All records used by the skills, merged by tools/build.py.",
                                          "rules": rules, "sources": sources}, indent=1, ensure_ascii=False) + "\n").encode()
    out["data/rules.csv"] = flat_csv(rules, sources)
    out["data/questions.csv"] = questions_csv()
    return out


SCRIPT = {"dubai-buying-costs": "buying_costs.py", "dubai-rent-increase": "rent_increase.py",
          "dubai-tenancy-notices": "notices.py", "dubai-move-in-costs": "move_in.py",
          "dubai-dld-open-data": "dld_data.py"}


def questions_csv():
    """The test questions of tests/questions.json as one table, for the dataset editions."""
    qs = json.load(open(os.path.join(ROOT, "tests", "questions.json"), encoding="utf-8"))["questions"]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id", "skill", "question", "trap", "command", "checks", "why"])
    for q in qs:
        w.writerow([q["id"], q["skill"], q["question"], q.get("trap") or "",
                    " ".join(["python3", "%s/scripts/%s" % (q["skill"], SCRIPT[q["skill"]])] + q["args"]),
                    json.dumps(q["checks"], ensure_ascii=False, separators=(",", ":")), q["why"]])
    return buf.getvalue().encode()


CSV_COLUMNS = ["id", "skills", "title", "value", "unit", "effective_from", "until", "kind", "source_ids", "source_urls",
               "where", "source_read_on", "from_repo"]


def flat_csv(rules, sources):
    """One row per record: the table described in data/README.md."""
    used = {}
    for skill, want in SKILLS.items():
        for w in want:
            used.setdefault(w, []).append(skill)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for r in sorted(rules, key=lambda r: (r["id"], r.get("effective_from") or "")):
        ids = [s["id"] for s in r["sources"]]
        w.writerow([r["id"], " ".join(used.get(r["id"], [])), r["title"],
                    json.dumps(r["value"], ensure_ascii=False, separators=(",", ":")), r.get("unit") or "",
                    r.get("effective_from") or "", r.get("_until") or "", r.get("kind") or "",
                    " ".join(ids), " ".join(sources[i]["url"] for i in ids),
                    " | ".join(s.get("where") or "" for s in r["sources"]),
                    " ".join(sources[i].get("checked") or "" for i in ids), r["_from_repo"]])
    return buf.getvalue().encode()


def main():
    check = "--check" in sys.argv
    bad = []
    for rel, content in outputs().items():
        path = os.path.join(ROOT, rel)
        old = open(path, "rb").read() if os.path.exists(path) else None
        if old == content:
            continue
        if check:
            bad.append(rel)
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "wb").write(content)
            print("wrote", rel)
    if bad:
        print("out of date, run python3 tools/build.py:", *bad, sep="\n  ")
        return 1
    print("build ok" if check else "done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
