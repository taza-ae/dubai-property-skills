"""Static checks: skill folders follow the open SKILL.md format, scripts import nothing that reaches the
network or writes, and every rule record cites an official source with a read date.
Run: python3 -m unittest discover -s tests -p 'test_*.py'"""
import ast
import json
import os
import re
import unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILLS = sorted(d for d in os.listdir(os.path.join(ROOT, "skills")) if not d.startswith("."))
ALLOWED_IMPORTS = {"argparse", "calendar", "csv", "datetime", "gzip", "io", "json", "math", "os", "runpy",
                   "statistics", "sys", "taza_rules"}


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    out = {}
    for line in m.group(1).splitlines():
        if re.match(r"^[a-z_]+:", line):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


class SkillFormat(unittest.TestCase):
    def test_five_skills(self):
        self.assertEqual(len(SKILLS), 5)

    def test_frontmatter(self):
        for s in SKILLS:
            fm = frontmatter(open(os.path.join(ROOT, "skills", s, "SKILL.md"), encoding="utf-8").read())
            self.assertIsNotNone(fm, s)
            self.assertEqual(fm.get("name"), s, "name must match the folder")
            self.assertRegex(s, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertLessEqual(len(s), 64)
            self.assertTrue(0 < len(fm.get("description", "")) <= 1024, s)

    def test_each_skill_names_this_release(self):
        with open(os.path.join(ROOT, "CITATION.cff"), encoding="utf-8") as f:
            release = re.search(r'^version: *"?([0-9.]+)', f.read(), re.M).group(1)
        for s in SKILLS:
            with open(os.path.join(ROOT, "skills", s, "SKILL.md"), encoding="utf-8") as f:
                self.assertIn('\n  version: "%s"\n' % release, f.read(), s)

    def test_credit_line_in_each_skill(self):
        for s in SKILLS:
            self.assertIn("Source: Taza (https://taza.ae), dubai-property-skills",
                          open(os.path.join(ROOT, "skills", s, "SKILL.md"), encoding="utf-8").read())


class ScriptSafety(unittest.TestCase):
    def scripts(self):
        for s in SKILLS:
            d = os.path.join(ROOT, "skills", s, "scripts")
            for f in os.listdir(d):
                if f.endswith(".py"):
                    yield os.path.join(d, f)

    def test_imports_are_local_only(self):
        for p in self.scripts():
            tree = ast.parse(open(p, encoding="utf-8").read())
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [(node.module or "").split(".")[0]]
                for n in names:
                    self.assertIn(n, ALLOWED_IMPORTS, "%s imports %s" % (p, n))

    def test_no_write_calls(self):
        for p in self.scripts():
            tree = ast.parse(open(p, encoding="utf-8").read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "open":
                    for a in node.args[1:2] + [k.value for k in node.keywords if k.arg == "mode"]:
                        if isinstance(a, ast.Constant):
                            self.assertFalse(set(str(a.value)) & set("wax+"), "%s opens for writing" % p)
                if isinstance(node, ast.Attribute) and node.attr in {"remove", "unlink", "rename", "rmtree", "makedirs",
                                                                     "mkdir", "system", "popen", "write_text", "write_bytes"}:
                    self.fail("%s uses %s" % (p, node.attr))


class RuleData(unittest.TestCase):
    def test_every_rule_cited(self):
        d = json.load(open(os.path.join(ROOT, "data", "rules.json"), encoding="utf-8"))
        for r in d["rules"]:
            self.assertTrue(r["sources"], r["id"])
            self.assertRegex(r.get("checked") or "", r"^\d{4}-\d{2}-\d{2}$", r["id"])
            for s in r["sources"]:
                src = d["sources"][s["id"]]
                self.assertTrue(src["url"].startswith("https://"), s["id"])
                self.assertRegex(src.get("checked") or "", r"^\d{4}-\d{2}-\d{2}$", s["id"])

    def test_versions_do_not_overlap(self):
        d = json.load(open(os.path.join(ROOT, "data", "rules.json"), encoding="utf-8"))
        by = {}
        for r in d["rules"]:
            by.setdefault(r["id"], []).append(r)
        for rid, vs in by.items():
            vs = sorted(vs, key=lambda r: r.get("effective_from") or "")
            for a, b in zip(vs, vs[1:]):
                self.assertTrue(a.get("_until") and a["_until"] <= (b.get("effective_from") or ""), rid)


if __name__ == "__main__":
    unittest.main()
