"""Run the 40 questions of tests/questions.json through the skill scripts and score them.

Each question runs as a separate process under tests/guard_run.py (no network, no writes, no
subprocesses), from a temporary working folder, the way an assistant would call the script.
Besides the question's own checks, every answer must cite at least one rule with an official URL and a
read date (except the DLD file reader, which cites the data source), and carry the credit line.

  python3 tests/run_questions.py            print a table, exit 1 on any failure
  python3 tests/run_questions.py --report   also print the Markdown table used in tests/RESULTS.md
This scores the scripts and the data, not any assistant or model.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SCRIPTS = {"dubai-buying-costs": "buying_costs.py", "dubai-rent-increase": "rent_increase.py",
           "dubai-tenancy-notices": "notices.py", "dubai-move-in-costs": "move_in.py",
           "dubai-dld-open-data": "dld_data.py"}
CREDIT = "Source: Taza (https://taza.ae), dubai-property-skills, CC BY 4.0"


def get(d, path):
    for part in path.split("."):
        d = d[part]
    return d


def check(c, out, code, err):
    kind = c[0]
    if kind == "exit":
        return code == c[1], "exit %s" % code
    if kind == "error":
        return c[1] in err, err.strip()[:80]
    if code != 0:
        return False, "exit %s: %s" % (code, err.strip()[:120])
    if kind == "cites":
        return any(r["rule"] == c[1] and "no_longer_in_force_from" not in r for r in out["rules"]), "cites %s" % c[1]
    if kind == "cites_old":
        return any(r["rule"] == c[1] and "no_longer_in_force_from" in r for r in out["rules"]), "cites old %s" % c[1]
    if kind == "warning":
        return any(c[1] in w for w in out.get("warnings", [])), "warning"
    if kind == "rule_value":
        return any(r["rule"] == c[1] and r["value"] == c[2] for r in out["rules"]), "rule value"
    if kind == "rule_note":
        return any(r["rule"] == c[1] and c[2] in (r.get("note") or "") for r in out["rules"]), "rule note"
    if kind == "rule_len":
        return any(r["rule"] == c[1] and len(r["value"]) == c[2] for r in out["rules"]), "rule length"
    if kind == "line":
        return any(l["rule"] == c[1] and abs(l["amount"] - c[2]) < 0.005 for l in out["result"]["lines"]), "line"
    if kind == "group_median":
        return any(g["group"] == c[1] and g.get("median") == c[2] for g in out["result"]["groups"]), "group median"
    v = get(out, c[0])
    if c[1] == "eq":
        ok = abs(v - c[2]) < 0.005 if isinstance(c[2], float) or (isinstance(v, float) and not isinstance(c[2], bool)) else v == c[2]
        return ok, "%s = %r" % (c[0], v)
    if c[1] == "contains":
        text = " ".join(v) if isinstance(v, list) else str(v)
        return c[2] in text, "%s contains" % c[0]
    if c[1] == "len":
        return len(v) == c[2], "%s len %d" % (c[0], len(v))
    raise ValueError("unknown check %r" % (c,))


def basic(out, skill):
    """Every answer: credit, and each cited rule has an official URL and a read date."""
    if out.get("credit") != CREDIT:
        return False, "no credit line"
    if skill == "dubai-dld-open-data":
        return bool(out["result"].get("data_source")), "data source"
    if not out["rules"]:
        return False, "no rule cited"
    for r in out["rules"]:
        for s in r["sources"]:
            if not (s["url"].startswith("https://") and s.get("checked")):
                return False, "source without url or date in %s" % r["rule"]
    return True, "cited"


def run(q, cwd):
    script = os.path.join(ROOT, "skills", q["skill"], "scripts", SCRIPTS[q["skill"]])
    args = [os.path.join(ROOT, a) if a.startswith("tests/fixtures/") else a for a in q["args"]]
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "guard_run.py"), script] + args,
                       cwd=cwd, capture_output=True, text=True, timeout=120, env={"PATH": os.environ.get("PATH", "")})
    out = json.loads(p.stdout) if p.returncode == 0 and p.stdout.strip() else {}
    if "blocked by test guard" in p.stderr:
        return False, ["guard: " + p.stderr.strip().splitlines()[-1]]
    results = [check(c, out, p.returncode, p.stderr) for c in q["checks"]]
    if p.returncode == 0:
        results.append(basic(out, q["skill"]))
    fails = [msg for ok, msg in results if not ok]
    return not fails, fails


def main():
    qs = json.load(open(os.path.join(HERE, "questions.json"), encoding="utf-8"))["questions"]
    rows, passed = [], 0
    with tempfile.TemporaryDirectory() as cwd:
        for q in qs:
            ok, fails = run(q, cwd)
            passed += ok
            rows.append((q, ok, fails))
            print("%s %2d %-22s %s" % ("PASS" if ok else "FAIL", q["id"], q["skill"], q["question"][:70]))
            for f in fails:
                print("       ", f)
    traps = [r for r in rows if "trap" in r[0]]
    print("\n%d of %d passed; traps %d of %d" % (passed, len(rows), sum(r[1] for r in traps), len(traps)))
    if "--report" in sys.argv:
        print("\n| # | Skill | Question | Trap | Result |\n|---|---|---|---|---|")
        for q, ok, _ in rows:
            print("| %d | %s | %s | %s | %s |" % (q["id"], q["skill"].replace("dubai-", ""), q["question"].replace("|", "/"),
                                                q.get("trap", ""), "pass" if ok else "**fail**"))
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
