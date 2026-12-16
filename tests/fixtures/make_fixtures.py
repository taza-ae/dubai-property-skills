"""Write the SYNTHETIC test files in this folder. Every value is invented: the areas are called
TEST AREA, ids are counters, prices are chosen so the expected medians are easy to check by hand.
Only the column names are those of the real DLD files. Run: python3 tests/fixtures/make_fixtures.py"""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
tx_cols = [f["name"] for f in json.load(open(os.path.join(ROOT, "data/upstream/schema/transactions.json")))["fields"]]
rc_cols = [f["name"] for f in json.load(open(os.path.join(ROOT, "data/upstream/schema/rent_contracts.json")))["fields"]]

def blank(cols): return {c: "" for c in cols}

rows = []
n = 0
def tx(area, rooms, price, proc=11, group=1, date="2026-03-15"):
    global n; n += 1
    r = blank(tx_cols)
    r.update(transaction_id="T-%05d" % n, procedure_id=str(proc), trans_group_id=str(group), instance_date=date,
             area_name_en=area, rooms_en=rooms, actual_worth=str(price), property_usage_en="Residential",
             property_type_en="Unit", reg_type_en="Existing Properties", load_timestamp="2026-12-01T00:00:00.000Z")
    rows.append(r)
# TEST AREA ONE: 40 sales of 1 B/R at 1,000,000..1,390,000 step 10,000 -> median 1,195,000
for i in range(40): tx("TEST AREA ONE", "1 B/R", 1_000_000 + i * 10_000)
# TEST AREA TWO: 31 sales of Studio at 600,000 -> median 600,000
for i in range(31): tx("TEST AREA TWO", "Studio", 600_000)
# TEST AREA THREE: 5 sales only -> pooled
for i in range(5): tx("TEST AREA THREE", "2 B/R", 2_000_000)
# not sale prices: 10 mortgages (13, group 2), 6 gifts (9, group 3), 4 lease-to-own in both groups (110)
for i in range(10): tx("TEST AREA ONE", "1 B/R", 900_000, proc=13, group=2)
for i in range(6): tx("TEST AREA ONE", "1 B/R", 50_000_000, proc=9, group=3)
for g in (1, 2):
    for i in range(2): tx("TEST AREA ONE", "1 B/R", 777_000, proc=110, group=g)
# 2 rows with a Hijri year, 3 rows in 2025
tx("TEST AREA ONE", "1 B/R", 1_000_000, date="1416-05-01"); tx("TEST AREA ONE", "1 B/R", 1_000_000, date="1417-01-01")
for i in range(3): tx("TEST AREA ONE", "1 B/R", 9_999_999, date="2025-06-01")
with open(os.path.join(HERE, "synthetic_transactions.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, tx_cols); w.writeheader(); w.writerows(rows)

rc = []
def rent(cid, line, units, amount, reg="New", rooms="1bed room+Hall", date="2026-02-01"):
    r = blank(rc_cols)
    r.update(contract_id=cid, line_number=str(line), no_of_prop=str(units), annual_amount=str(amount),
             contract_amount=str(amount), contract_start_date=date, contract_end_date="2027-01-31",
             area_name_en="TEST AREA ONE", ejari_property_sub_type_en=rooms, contract_reg_type_en=reg,
             property_usage_en="Residential", load_timestamp="2026-12-01T00:00:00.000Z")
    rc.append(r)
# 35 new single-unit contracts at 60,000 and 35 renewals at 80,000
for i in range(35): rent("N%03d" % i, 1, 1, 60_000)
for i in range(35): rent("R%03d" % i, 1, 1, 80_000, reg="Renew")
# one contract of 3 properties (3 rows) -> left out
for line in (1, 2, 3): rent("M001", line, 3, 300_000)
# a contract starting in 2205 -> outside dates
rent("F001", 1, 1, 70_000, date="2205-01-01")
with open(os.path.join(HERE, "synthetic_rent_contracts.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rc_cols); w.writeheader(); w.writerows(rc)

# website export format (column names as on the DLD page), dates dd-mm-yyyy
site_cols = ["Transaction Number", "Transaction Date", "Transaction Type", "Transaction sub type", "Registration type",
             "Is Free Hold?", "Usage", "Area", "Property Type", "Property Sub Type", "Amount", "Transaction Size (sq.m)",
             "Property Size (sq.m)", "Room(s)", "Parking", "Nearest Metro", "Nearest Mall", "Nearest Landmark",
             "No. of Buyer", "No. of Seller", "Master Project", "Project"]
site = []
for i in range(30):
    r = {c: "" for c in site_cols}
    r.update({"Transaction Number": "S-%03d" % i, "Transaction Date": "15-04-2026", "Transaction Type": "Sales",
              "Transaction sub type": "Sell", "Usage": "Residential", "Area": "TEST AREA ONE", "Amount": "1,500,000",
              "Room(s)": "1 B/R"})
    site.append(r)
for i in range(4):
    r = {c: "" for c in site_cols}
    r.update({"Transaction Number": "S-M%02d" % i, "Transaction Date": "15-04-2026", "Transaction Type": "Mortgages",
              "Transaction sub type": "Mortgage Registration", "Usage": "Residential", "Area": "TEST AREA ONE",
              "Amount": "800,000", "Room(s)": "1 B/R"})
    site.append(r)
with open(os.path.join(HERE, "synthetic_site_export.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, site_cols); w.writeheader(); w.writerows(site)
with open(os.path.join(HERE, "not_a_dld_file.csv"), "w", encoding="utf-8") as f:
    f.write("name,city\nA,Dubai\n")
print("fixtures written")
