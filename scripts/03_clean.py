"""Turn the 15-minute WebTRIS rows into an hourly fact table.

Definitions (also in docs/data_notes.md):
- Vehicle length classes from WebTRIS: 0-520 cm, 521-660 cm, 661-1160 cm, 1160+ cm.
- HGV (proxy) = vehicles longer than 660 cm (661-1160 plus 1160+). Counted by length, so it
  includes some coaches and large vans and is not a registered-goods-vehicle count.
- Large HGV (proxy) = 1160+ cm, typically articulated lorries.
- A "slow" quarter-hour is one whose average speed is below SLOW_MPH.
- Rows with a missing count or speed are dropped and counted in the quality log.
Output: data/clean/fact_traffic_hourly.csv, dim_hour.csv, data_quality.csv.
"""
import collections, csv, glob, gzip, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "clean"
SLOW_MPH = 50


def num(v):
    v = v.strip()
    return int(float(v)) if v else None


def main():
    sites = {r["site_id"]: r for r in csv.DictReader(open(OUT / "dim_site.csv"))}
    agg = collections.defaultdict(lambda: [0] * 9)  # veh, hgv, large, speed*veh, intervals, slow_int, hgv_slow, veh_slow, bad_sum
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
    with open(OUT / "fact_traffic_hourly.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["site_id", "date", "hour", "vehicles", "hgv", "hgv_large", "speed_x_vehicles",
                    "intervals", "slow_intervals", "hgv_slow", "vehicles_slow"])
        for (sid, d, h), a in sorted(agg.items()):
            w.writerow([sid, d, h, a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7]])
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
