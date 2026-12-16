"""Shared helper of the dubai-property-skills scripts: read the skill's own rule file, pick the
version of a rule in force on a date, and print an answer that carries its sources.

Standard library only. Reads files inside the skill folder; opens no network connection and
writes no file. A copy of this module sits in every skill's scripts/ folder (kept identical by
tools/build.py), so each skill folder works on its own.

Source: Taza (https://taza.ae), dubai-property-skills. Code MIT, data CC BY 4.0.
"""
import datetime as _dt
import json as _json
import math as _math
import os as _os
import sys as _sys

CREDIT = "Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0"
HERE = _os.path.dirname(_os.path.abspath(__file__))
DATA_DIR = _os.path.normpath(_os.path.join(HERE, "..", "data"))


def load(name="rules.json"):
    with open(_os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return _json.load(f)


DATA = load() if _os.path.exists(_os.path.join(DATA_DIR, "rules.json")) else {"rules": [], "sources": {}}


def today():
    return _dt.date.today().isoformat()


def parse_date(s, what="date"):
    try:
        return _dt.date.fromisoformat(s)
    except (TypeError, ValueError):
        raise ValueError("%s must be YYYY-MM-DD, got %r" % (what, s))


def money(x):
    """Round half up to fils."""
    return _math.floor(x * 100 + 0.5 + 1e-9) / 100


def rule(rule_id, on=None):
    """The version of a rule in force on a date (YYYY-MM-DD, default today).

    '_until' is the first day a version no longer applies (tools/build.py writes it from the
    upstream 'effective_to', whose meaning differs between the source repositories).
    """
    on = on or today()
    found = False
    for r in DATA["rules"]:
        if r["id"] != rule_id:
            continue
        found = True
        if r.get("effective_from") and on < r["effective_from"]:
            continue
        if r.get("_until") and on >= r["_until"]:
            continue
        return r
    if not found:
        raise KeyError("this skill has no rule %s" % rule_id)
    raise KeyError("no version of %s in force on %s" % (rule_id, on))


def value(rule_id, on=None):
    return rule(rule_id, on)["value"]


def versions(rule_id):
    return [r for r in DATA["rules"] if r["id"] == rule_id]


def cite(rule_id, on=None):
    """A rule with its value, dates and official sources, ready to quote."""
    return cite_record(rule(rule_id, on))


def cite_record(r):
    """Like cite(), for a given version of a rule (also one no longer in force)."""
    rule_id = r["id"]
    out = {"rule": rule_id, "title": r["title"], "value": r["value"], "unit": r.get("unit"),
           "applies_to": r.get("applies_to"),
           "effective_from": r.get("effective_from"), "effective_from_basis": r.get("effective_from_basis"),
           "effective_to": r.get("effective_to"), "checked": r.get("checked"), "sources": []}
    if r.get("note"):
        out["note"] = r["note"]
    if r.get("_until"):
        out["no_longer_in_force_from"] = r["_until"]
    if r.get("kind") == "secondary":
        out["source_kind"] = "official news release, not the legal text"
    for s in r["sources"]:
        rec = DATA["sources"][s["id"]]
        out["sources"].append({"title": rec["title"], "publisher": rec.get("publisher"), "url": rec["url"],
                               "where": s.get("where"), "archive": rec.get("archive"),
                               "checked": rec.get("checked")})
    return out


def rule_command(rule_id, on):
    """Return (used, records, warnings) for printing one rule, in force or not."""
    vs = versions(rule_id)
    if not vs:
        raise KeyError("this skill has no rule %s; run the list command" % rule_id)
    try:
        rule(rule_id, on)
        return [rule_id], [], []
    except KeyError:
        last = vs[-1]
        if last.get("_until") and last["_until"] <= on:
            return [], [last], ["Rule %s is no longer in force: it ended on %s. Do not apply it." % (rule_id, last["_until"])]
        return [], [vs[0]], ["Rule %s was not yet in force on %s." % (rule_id, on)]


def rule_ids():
    seen = []
    for r in DATA["rules"]:
        if r["id"] not in seen:
            seen.append(r["id"])
    return seen


def emit(answer, used, on, fmt="json", help_needed=None, warnings=None, not_covered=None, records=()):
    """Print the answer: result, every rule used with its sources, when to get help, credit.

    used: rule ids, cited in the version in force on 'on'. records: explicit versions to cite as well.
    """
    payload = {"on": on, "result": answer,
               "rules": [cite(u, on) for u in dict.fromkeys(used)] + [cite_record(r) for r in records]}
    if warnings:
        payload["warnings"] = warnings
    if not_covered:
        payload["not_covered"] = not_covered
    if help_needed:
        payload["get_help"] = help_needed
    payload["disclaimer"] = "Official rules and fees, not legal or financial advice. The official source prevails."
    payload["credit"] = CREDIT
    if fmt == "text":
        print(as_text(payload))
    else:
        print(_json.dumps(payload, indent=2, ensure_ascii=False))
    return payload


def _fmt(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, (int, float)) and not isinstance(v, bool) and abs(v) >= 1000:
        return "{:,.2f}".format(v).rstrip("0").rstrip(".")
    return str(v)


def as_text(p):
    lines = []
    res = p["result"]
    if isinstance(res, dict):
        for k, v in res.items():
            if isinstance(v, list):
                lines.append("%s:" % k)
                for item in v:
                    if isinstance(item, dict) and "label" in item and "amount" in item:
                        lines.append("  %-44s %12s" % (item["label"], _fmt(item["amount"])))
                    else:
                        lines.append("  - %s" % (item if not isinstance(item, dict) else _json.dumps(item, ensure_ascii=False)))
            elif isinstance(v, dict):
                lines.append("%s: %s" % (k, _json.dumps(v, ensure_ascii=False)))
            else:
                lines.append("%s: %s" % (k, _fmt(v)))
    else:
        lines.append(str(res))
    for w in p.get("warnings", []):
        lines.append("! " + w)
    lines.append("")
    for r in p["rules"]:
        src = r["sources"][0]
        lines.append("Rule %s: %s" % (r["rule"], r["title"]))
        lines.append("  %s, %s" % (src["title"], src.get("where") or ""))
        lines.append("  %s" % src["url"])
        lines.append("  in force from %s, source read %s" % (r["effective_from"] or "(no date on the page)", src.get("checked") or r["checked"]))
    for h in p.get("get_help", []):
        lines.append("Get help: " + h)
    lines.append(p["credit"])
    return "\n".join(lines)


def run(main):
    """Call main(); print a JSON error and exit 2 on bad input."""
    try:
        _sys.exit(main())
    except (KeyError, ValueError) as e:
        msg = e.args[0] if e.args else str(e)
        print(_json.dumps({"error": msg, "credit": CREDIT}, ensure_ascii=False), file=_sys.stderr)
        _sys.exit(2)
