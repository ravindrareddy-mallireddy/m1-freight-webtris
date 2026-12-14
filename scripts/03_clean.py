"""Turn the 15-minute WebTRIS rows into an hourly fact table.

Definitions (also in docs/data_notes.md):
- Vehicle length classes from WebTRIS: 0-520 cm, 521-660 cm, 661-1160 cm, 1160+ cm.
- HGV (proxy) = vehicles longer than 660 cm (661-1160 plus 1160+). Counted by length, so it
  includes some coaches and large vans and is not a registered-goods-vehicle count.
- Large HGV (proxy) = 1160+ cm, typically articulated lorries.
- A "slow" quarter-hour is one whose average speed is below SLOW_MPH.
- Rows with a missing count or speed are dropped and counted in the quality log.
- HGV delay hours: for each slow quarter-hour, HGVs x section length x (1/speed - 1/60 mph). The section length is
  the road distance along that carriageway between the two junctions, from OpenStreetMap (data/clean/section_lengths.csv). Speeds under 10 mph
  count as 10. Quarter-hours at 50 mph or faster add no delay.
Output: data/clean/fact_traffic_hourly.csv, dim_hour.csv, data_quality.csv.
"""
import collections, csv, glob, gzip, math, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "clean"
SLOW_MPH = 50
REF_MPH = 60      # statutory motorway limit for HGVs over 7.5 tonnes; the free-flow reference for delay
MIN_MPH = 10      # speeds below this are treated as 10 mph so a stopped reading cannot give infinite delay
KM_PER_MILE = 1.609344


def km(a, b):
    """Straight-line distance between two (lat, lon) points in km (haversine)."""
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dl = math.radians(b[1] - a[1])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


def section_lengths():
    """Road length in km of each junction-to-junction section and direction (see 01b_road_lengths.py)."""
    rows = {(r["section"], r["direction"]): float(r["road_km"]) for r in csv.DictReader(open(OUT / "section_lengths.csv"))}
    return lambda section, direction: rows[(section, direction)]


def num(v):
    v = v.strip()
    return int(float(v)) if v else None


def main():
    sites = {r["site_id"]: r for r in csv.DictReader(open(OUT / "dim_site.csv"))}
    seclen = section_lengths()
    for r in sites.values():
        r["section_km"] = round(seclen(r["section"], r["direction"]), 3)
    with open(OUT / "dim_site.csv", "w", newline="") as f:  # adds section_km; safe to rerun
        cols = ["site_id", "site_name", "direction", "section", "section_order", "latitude", "longitude", "section_km"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(sites.values())
    agg = collections.defaultdict(lambda: [0] * 9 + [0.0])  # veh, hgv, large, speed*veh, intervals, slow_int, hgv_slow, veh_slow, bad_sum, hgv_delay_hours
    quality = {}
    for sid in sites:
        q = quality[sid] = {"rows": 0, "dropped_missing": 0, "class_sum_mismatch": 0, "rows_expected": 0}
        for f in sorted(glob.glob(str(RAW / sid / "*.csv.gz"))):
            for r in csv.DictReader(gzip.open(f, "rt")):
                q["rows"] += 1
                try:
                    c1, c2, c3, c4 = (num(r[k]) for k in ("0 - 520 cm", "521 - 660 cm", "661 - 1160 cm", "1160+ cm"))
                    mph, vol, ti = num(r["Avg mph"]), num(r["Total Volume"]), num(r["Time Interval"])
                except ValueError:
                    q["dropped_missing"] += 1
                    continue
                if None in (c1, c2, c3, c4, mph, vol, ti):
                    q["dropped_missing"] += 1
                    continue
                bad = int(c1 + c2 + c3 + c4 != vol)
                q["class_sum_mismatch"] += bad
                date, hour = r["Report Date"][:10], ti // 4
                a = agg[(sid, date, hour)]
                hgv = c3 + c4
                slow = mph < SLOW_MPH
                a[0] += vol; a[1] += hgv; a[2] += c4; a[3] += mph * vol; a[4] += 1
                a[5] += int(slow); a[6] += hgv if slow else 0; a[7] += vol if slow else 0; a[8] += bad
                if slow:  # excess travel time over the section at this speed compared with REF_MPH
                    miles = float(sites[sid]["section_km"]) / KM_PER_MILE
                    a[9] += hgv * miles * (1 / max(mph, MIN_MPH) - 1 / REF_MPH)
    with open(OUT / "fact_traffic_hourly.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["site_id", "date", "hour", "vehicles", "hgv", "hgv_large", "speed_x_vehicles",
                    "intervals", "slow_intervals", "hgv_slow", "vehicles_slow", "hgv_delay_hours"])
        for (sid, d, h), a in sorted(agg.items()):
            w.writerow([sid, d, h, a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7], round(a[9], 3)])
    periods = lambda h: ("Night (00-05)" if h < 6 else "Morning (06-09)" if h < 10 else "Midday (10-15)" if h < 16
                         else "Evening (16-19)" if h < 20 else "Late (20-23)")
    with open(OUT / "dim_hour.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["hour", "hour_label", "period"])
        for h in range(24):
            w.writerow([h, f"{h:02d}:00", periods(h)])
    with open(OUT / "data_quality.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["site_id", "site_name", "rows", "dropped_missing", "class_sum_mismatch", "hours_in_fact", "share_of_expected_hours"])
        for sid, q in quality.items():
            hours = sum(1 for k in agg if k[0] == sid)
            w.writerow([sid, sites[sid]["site_name"], q["rows"], q["dropped_missing"], q["class_sum_mismatch"], hours, round(hours / (365 * 24), 4)])
    print(f"fact rows: {len(agg):,}")
    print("sites with <90% of expected hours:", [(sites[s]['site_name']) for s in quality if sum(1 for k in agg if k[0] == s) / (365 * 24) < 0.90])
    print("total dropped rows:", sum(q['dropped_missing'] for q in quality.values()),
          " class-sum mismatches:", sum(q['class_sum_mismatch'] for q in quality.values()))


if __name__ == "__main__":
    main()
