"""Draw img/terminal.svg (the README animation) from real script output, and the two plain charts in figures/.
Standard library only. Run from the repository root: python3 tools/make_figures.py"""
import html
import json
import os
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ON = "2026-12-17"


def run(skill, script, *args):
    p = subprocess.run([sys.executable, os.path.join(ROOT, "skills", skill, "scripts", script), "--on", ON, "--format", "text", *args],
                       capture_output=True, text=True, check=True)
    return p.stdout.splitlines()


def short(s, n=104):
    return s if len(s) <= n else s[: n - 1] + "…"


def scene(cmd, lines, keep):
    out, seen_in_force = [("cmd", "$ " + cmd)], False
    for l in lines:
        if any(l.startswith(k) or l.strip().startswith(k) for k in keep):
            if l.strip().startswith("in force"):
                if seen_in_force:
                    continue
                seen_in_force = True
            out.append(("out", short(l)))
    return out


def terminal():
    s1 = scene("python3 rent_increase.py check --current 90000 --index 110000 --proposed 99000",
               run("dubai-rent-increase", "rent_increase.py", "check", "--current", "90000", "--index", "110000", "--proposed", "99000"),
               ["gap_pct", "max_increase_pct", "max_new_rent", "proposed_within_cap", "proposed_over_cap_by",
                "Rule rent.increase_cap", "Decree No. (43)", "https://dlp", "in force from 2013", "Source: Taza"])
    s2 = scene("python3 notices.py eviction --reason sale --lease-end 2027-06-30 --notice-date 2026-08-01 --served-by email",
               run("dubai-tenancy-notices", "notices.py", "eviction", "--reason", "sale", "--lease-end", "2027-06-30",
                   "--notice-date", "2026-08-01", "--served-by", "email"),
               ["latest_notice_date", "notice_valid_on_its_face", "- Notice too late", "- Served by email",
                "Rule rent.eviction_notice", "in force from 2008", "Source: Taza"])
    # drop duplicate 'in force' lines beyond the first per scene
    W, LH, TOP, PAD = 960, 21, 52, 18
    H = TOP + LH * max(len(s1), len(s2)) + 30
    T, per = 22.0, [0.0, 11.0]
    css, body = [], []
    n = 0
    for si, sc in enumerate([s1, s2]):
        start = per[si]
        end = start + 10.6
        for i, (kind, text) in enumerate(sc):
            t_in = start + (0.4 if i == 0 else 1.6 + 0.42 * i)
            a, b, c = t_in / T * 100, min(t_in + 0.25, end) / T * 100, end / T * 100
            css.append("@keyframes k%d{0%%,%.2f%%{opacity:0}%.2f%%,%.2f%%{opacity:1}%.2f%%,100%%{opacity:0}}" % (n, a, b, c, min(c + 0.6, 100)))
            css.append(".l%d{animation:k%d %.0fs linear infinite;opacity:0}" % (n, n, T))
            cls = "c" if kind == "cmd" else ("w" if ("False" in text or "too late" in text or "Served by" in text or "over_cap" in text)
                                              else ("s" if text.startswith("Source") else ("r" if text.startswith(("Rule", "  ")) else "o")))
            y = TOP + LH * (i + 1)
            body.append('<text class="l%d %s" x="%d" y="%d">%s</text>' % (n, cls, PAD, y, html.escape(text)))
            n += 1
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Two dubai-property-skills scripts answering a rent increase and an eviction notice question, with the law, its official link and the date it was read">
<title>dubai-property-skills in a terminal</title>
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;white-space:pre}}
.c{{fill:#7fd6c2;font-weight:600}}.o{{fill:#e6eef3}}.r{{fill:#9fb8c8}}.w{{fill:#ffb38a}}.s{{fill:#7fd6c2}}
{chr(10).join(css)}
@media (prefers-reduced-motion:reduce){{text{{animation:none!important;opacity:1!important}}}}
</style>
<rect width="{W}" height="{H}" rx="12" fill="#0f2a44"/>
<rect width="{W}" height="34" rx="12" fill="#163a5c"/><rect y="22" width="{W}" height="12" fill="#163a5c"/>
<circle cx="22" cy="17" r="6" fill="#ff6f61"/><circle cx="42" cy="17" r="6" fill="#ffc857"/><circle cx="62" cy="17" r="6" fill="#7fd6c2"/>
<text x="{W // 2}" y="22" text-anchor="middle" style="font-size:12.5px;fill:#9fb8c8">dubai-property-skills</text>
{chr(10).join(body)}
</svg>
'''
    open(os.path.join(ROOT, "img", "terminal.svg"), "w", encoding="utf-8").write(svg)
    print("img/terminal.svg", len(svg) // 1024, "KB")


def bands_chart():
    d = json.load(open(os.path.join(ROOT, "skills", "dubai-rent-increase", "data", "rules.json"), encoding="utf-8"))
    bands = next(r for r in d["rules"] if r["id"] == "rent.increase_cap")["value"]
    W, H, L, B, R, T = 720, 400, 70, 60, 30, 60
    x = lambda g: L + (W - L - R) * g / 60
    y = lambda p: H - B - (H - B - T) * p / 25
    steps = [(0, 10, 0), (10, 20, 5), (20, 30, 10), (30, 40, 15), (40, 60, 20)]
    assert [s[2] for s in steps] == [b["max_increase"] for b in bands]
    parts = []
    for g in range(0, 61, 10):
        parts.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#d9e1e7"/>' % (x(g), T, x(g), H - B))
        parts.append('<text x="%.1f" y="%d" text-anchor="middle">%d%%%s</text>' % (x(g), H - B + 20, g, "+" if g == 60 else ""))
    for p in range(0, 26, 5):
        parts.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#d9e1e7"/>' % (L, y(p), W - R, y(p)))
        parts.append('<text x="%d" y="%.1f" text-anchor="end">%d%%</text>' % (L - 8, y(p) + 4, p))
    for a, b, p in steps:
        parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#1f6f8b"/>' % (x(a) + 1, y(p), x(b) - x(a) - 2, y(0) - y(p)))
        if p:
            parts.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-weight="600">%d%%</text>' % ((x(a) + x(b)) / 2, y(p) - 6, p))
        else:
            parts.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-weight="600">none</text>' % ((x(a) + x(b)) / 2, y(0) - 6))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica,Arial,sans-serif" font-size="13" fill="#1d2b36">
<title>Largest rent increase at renewal in Dubai by how far the rent is below the index average (Decree No. 43 of 2013)</title>
<rect width="{W}" height="{H}" fill="#ffffff"/>
<text x="{L}" y="26" font-size="16" font-weight="700">Largest rent increase allowed at renewal, Dubai</text>
<text x="{L}" y="46" fill="#5b6b77">by how far the current rent is below the average of similar homes in the DLD Rental Index</text>
{chr(10).join(parts)}
<text x="{(L + W - R) / 2}" y="{H - 22}" text-anchor="middle" fill="#5b6b77">Rent below the index average</text>
<text x="{W - R}" y="{H - 6}" text-anchor="end" font-size="11" fill="#5b6b77">Source: Decree No. 43 of 2013, art. 1 (in force since 18 Dec 2013). Chart: Taza (taza.ae), dubai-property-skills, CC BY 4.0</text>
</svg>
'''
    open(os.path.join(ROOT, "figures", "rent-increase-bands.svg"), "w", encoding="utf-8").write(svg)


def fees_chart():
    p = subprocess.run([sys.executable, os.path.join(ROOT, "skills", "dubai-buying-costs", "scripts", "buying_costs.py"),
                        "--on", ON, "costs", "--price", "1500000", "--loan", "1200000"], capture_output=True, text=True, check=True)
    lines = json.loads(p.stdout)["result"]["lines"]
    groups = {}
    for l in lines:
        k = {"dld.transfer_fee": "Transfer fee, 4% of the price", "dld.mortgage_registration_fee": "Mortgage registration, 0.25% of the loan",
             "dld.trustee_fee_sale": "Trustee office fee with VAT"}.get(l["rule"], "Title deeds, map, knowledge and innovation fees")
        groups[k] = groups.get(k, 0) + l["amount"]
    items = sorted(groups.items(), key=lambda kv: -kv[1])
    total = sum(groups.values())
    W, H, L, T, BH = 720, 320, 310, 70, 34
    mx = items[0][1]
    parts = []
    for i, (k, v) in enumerate(items):
        yy = T + i * (BH + 16)
        w = (W - L - 110) * v / mx
        parts.append('<text x="%d" y="%d" text-anchor="end">%s</text>' % (L - 10, yy + BH / 2 + 5, html.escape(k)))
        parts.append('<rect x="%d" y="%d" width="%.1f" height="%d" fill="#1f6f8b"/>' % (L, yy, max(w, 2), BH))
        parts.append('<text x="%.1f" y="%d" font-weight="600">AED %s</text>' % (L + max(w, 2) + 8, yy + BH / 2 + 5, "{:,.0f}".format(v)))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica,Arial,sans-serif" font-size="13" fill="#1d2b36">
<title>Dubai Land Department fees on a AED 1.5 million home bought with a AED 1.2 million mortgage</title>
<rect width="{W}" height="{H}" fill="#ffffff"/>
<text x="20" y="26" font-size="16" font-weight="700">Land Department fees on a AED 1.5m home with a AED 1.2m mortgage</text>
<text x="20" y="46" fill="#5b6b77">Total AED {total:,.0f}, {total / 1500000 * 100:.2f}% of the price. Agency and bank fees not included.</text>
{chr(10).join(parts)}
<text x="20" y="{H - 26}" font-size="11" fill="#5b6b77">Sources: Executive Council Resolution No. 30 of 2013; Dubai Land Department e-service pages, read 17 Dec 2026.</text>
<text x="20" y="{H - 10}" font-size="11" fill="#5b6b77">Chart: Taza (taza.ae), dubai-property-skills, CC BY 4.0</text>
</svg>
'''
    open(os.path.join(ROOT, "figures", "buying-fees-1-5m.svg"), "w", encoding="utf-8").write(svg)


if __name__ == "__main__":
    terminal()
    bands_chart()
    fees_chart()
    print("figures written")
