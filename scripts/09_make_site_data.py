"""Write site/data.js, the pre-aggregated data behind the web page, from the clean CSVs.

rows:  [direction, section, day of week (0 = Mon), hour, vehicles, hgv, intervals, slow_intervals, hgv_slow, hgv_delay_hours]
mrows: [direction, day type (0 = weekday, 1 = weekend), month, vehicles, hgv, intervals, slow_intervals, hgv_slow, hgv_delay_hours]
direction: 0 = Northbound, 1 = Southbound. km is the road length of each section, mean of the two directions.
"""
import collections, csv, datetime as dt, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
VALUE_PER_HOUR = 89.09  # TAG data book A1.3.1 v2.03 OGV £86.48 (2023) uplifted 1.5%/yr to 2025

sites = {r["site_id"]: r for r in csv.DictReader(open(CLEAN / "dim_site.csv"))}
sections = [s for s, _ in sorted({(r["section"], int(r["section_order"])) for r in sites.values()}, key=lambda x: x[1])]
km = collections.defaultdict(list)
for r in sites.values():
    km[r["section"]].append(float(r["section_km"]))
DIRS = ["Northbound", "Southbound"]
agg, magg, months = collections.defaultdict(lambda: [0] * 5 + [0.0]), collections.defaultdict(lambda: [0] * 5 + [0.0]), set()
for r in csv.DictReader(open(CLEAN / "fact_traffic_hourly.csv")):
    s = sites[r["site_id"]]
    d = DIRS.index(s["direction"])
    day = dt.date.fromisoformat(r["date"]).weekday()
    vals = [int(r[c]) for c in ("vehicles", "hgv", "intervals", "slow_intervals", "hgv_slow")] + [float(r["hgv_delay_hours"])]
    month = r["date"][:7]
    months.add(month)
    for a in (agg[(d, sections.index(s["section"]), day, int(r["hour"]))], magg[(d, int(day >= 5), month)]):
        for i, v in enumerate(vals):
            a[i] += v
months = sorted(months)
out = {"m1": {
    "sections": sections,
    "km": [round(sum(km[s]) / len(km[s]), 3) for s in sections],
    "months": months,
    "rate": VALUE_PER_HOUR,
    "rows": [list(k) + a[:5] + [round(a[5], 3)] for k, a in sorted(agg.items())],
    "mrows": [[d, t, months.index(m)] + a[:5] + [round(a[5], 3)] for (d, t, m), a in sorted(magg.items())],
}}
(ROOT / "site" / "data.js").write_text("window.DATA=" + json.dumps(out, separators=(",", ":")) + ";\n")
print("site/data.js:", len(out["m1"]["rows"]), "rows,", len(out["m1"]["mrows"]), "month rows")
