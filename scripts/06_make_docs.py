"""Generate docs/dax_measures.md (from the TMDL) and docs/expected_values.md (from the clean CSVs)."""
import collections, csv, datetime as dt, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN, DOCS = ROOT / "data" / "clean", ROOT / "docs"
tmdl = next((ROOT / "powerbi").glob("*.SemanticModel")) / "definition" / "tables" / "_Measures.tmdl"
blocks = re.findall(r"(?:\t/// (.*)\n)?\tmeasure '([^']+)' = (.*)\n\t\tformatString: (.*)\n\t\tdisplayFolder: (.*)\n", tmdl.read_text())
out = ["# DAX measures (copy and paste)", "",
       "Generated from the TMDL model, so it matches `powerbi/`. In Power BI Desktop choose **Home → New measure**, paste one block, press Enter.",
       "**Create them in the order shown**: later measures use earlier ones. Then set Format and Display folder from the line under each block.", ""]
for desc, n, e, f, d in blocks:
    out += [f"## {n}", "", "```dax", f"{n} = {e}", "```", f"- Format: `{f}`  |  Display folder: {d}" + (f"  |  {desc}" if desc else ""), ""]
(DOCS / "dax_measures.md").write_text("\n".join(out))

sites = {r["site_id"]: r for r in csv.DictReader(open(CLEAN / "dim_site.csv"))}
tot = collections.Counter(); site_slow = collections.Counter(); hr = collections.defaultdict(lambda: [0, 0]); dt_ = collections.defaultdict(lambda: [0, 0])
for r in csv.DictReader(open(CLEAN / "fact_traffic_hourly.csv")):
    v, h, hs = int(r["vehicles"]), int(r["hgv"]), int(r["hgv_slow"])
    tot["v"] += v; tot["h"] += h; tot["hs"] += hs; tot["dh"] += float(r["hgv_delay_hours"]); tot["si"] += int(r["slow_intervals"]); tot["i"] += int(r["intervals"])
    site_slow[sites[r["site_id"]]["site_name"]] += hs
    hr[int(r["hour"])][0] += v; hr[int(r["hour"])][1] += h
    k = "Weekend" if dt.date.fromisoformat(r["date"]).weekday() >= 5 else "Weekday"
    dt_[k][0] += v; dt_[k][1] += h
VALUE_PER_HOUR = 89.09  # TAG data book A1.3.1 v2.03 OGV £86.48 (2023) uplifted 1.5%/yr to 2025
e = ["# Expected values for testing the DAX", "",
     "Computed directly from `data/clean/fact_traffic_hourly.csv` with Python, independent of the model. With no filters applied, the model must show:", "",
     "| Measure | Expected |", "|---|---:|",
     f"| Vehicles | {tot['v']:,} |", f"| HGVs | {tot['h']:,} |", f"| HGV Share | {tot['h']/tot['v']:.1%} |",
     f"| Slow Share of Quarter-Hours | {tot['si']/tot['i']:.2%} |", f"| HGVs In Slow Traffic | {tot['hs']:,} |",
     f"| Weekday HGV Share | {dt_['Weekday'][1]/dt_['Weekday'][0]:.1%} |", f"| Weekend HGV Share | {dt_['Weekend'][1]/dt_['Weekend'][0]:.1%} |",
     f"| HGV Delay Hours | {tot['dh']:,.0f} |", f"| Avg Delay per Slow HGV (min) | {tot['dh']*60/tot['hs']:.1f} |",
     f"| HGV Delay Cost (GBP, at £{VALUE_PER_HOUR}/h) | £{tot['dh']*VALUE_PER_HOUR:,.0f} |",
     f"| HGV Delay Cost per Month (12 months) | £{tot['dh']*VALUE_PER_HOUR/12:,.0f} |", "",
     "HGV share by hour (all sites, all days):", "", "| Hour | HGV Share |", "|---|---:|"]
e += [f"| {h:02d}:00 | {hr[h][1]/hr[h][0]:.1%} |" for h in (3, 8, 12, 17, 22)]
e += ["", "Top 3 sites by HGVs In Slow Traffic (should rank 1 to 3):", "", "| Rank | Site | HGVs In Slow Traffic |", "|---|---|---:|"]
e += [f"| {i} | {n} | {v:,} |" for i, (n, v) in enumerate(site_slow.most_common(3), 1)]
(DOCS / "expected_values.md").write_text("\n".join(e) + "\n")
print("\n".join(e))
