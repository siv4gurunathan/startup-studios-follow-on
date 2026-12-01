"""Filter the raw Y Combinator directory to US companies in 2012-2023 batches.

Usage: python3 -I yc_filter.py <yc_all.json> <output_csv>
"""
import csv
import json
import sys

d = json.load(open(sys.argv[1]))
us = [x for x in d if "United States of America" in (x.get("regions") or []) or "America" in str(x.get("all_locations"))]
b = [x for x in us if any(str(y) in x.get("batch", "") for y in range(2012, 2024))]
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["studio", "company", "role_on_site"])
    for x in b:
        w.writerow(["Y Combinator", x["name"], x.get("status", "")])
print(f"US YC companies, batches 2012-2023: {len(b)}")
