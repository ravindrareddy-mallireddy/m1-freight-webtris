"""Download WebTRIS 15-minute 'Daily' reports for the chosen sites, one file per site-month.

Window: July 2025 to June 2026 (12 months). Data after about June 2026 was not yet available for
these sites when this was written. Resumable: existing files are skipped.
Output: data/raw/<site_id>/<yyyy-mm>.csv.gz and data/raw/manifest.csv.
"""
import calendar, csv, datetime as dt, gzip, io, json, pathlib, sys, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
API = "https://webtris.nationalhighways.co.uk/api/v1.0"
UA = {"User-Agent": "Mozilla/5.0"}
MONTHS = [(2025, m) for m in range(7, 13)] + [(2026, m) for m in range(1, 7)]
KEEP = ["Report Date", "Time Period Ending", "Time Interval", "0 - 520 cm", "521 - 660 cm",
        "661 - 1160 cm", "1160+ cm", "Avg mph", "Total Volume"]


def fetch(url, tries=5):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except OSError as e:
            if i == tries - 1:
                raise
            print(f"  retry {i + 1}: {e}", file=sys.stderr)
            time.sleep(3 * (i + 1))


def month_rows(site, y, m):
    last = calendar.monthrange(y, m)[1]
    rows, page = [], 1
    while True:
        url = (f"{API}/reports/01{m:02d}{y}/to/{last:02d}{m:02d}{y}/Daily"
               f"?sites={site}&page={page}&page_size=5000")
        body = fetch(url)
        if not body:
            return rows
        d = json.loads(body)
        rows += d["Rows"]
        if len(rows) >= d["Header"]["row_count"] or not d["Rows"]:
            return rows
        page += 1


def main():
    sites = list(csv.DictReader(open(ROOT / "data" / "clean" / "dim_site.csv")))
    manifest = []
    for s in sites:
        sid = s["site_id"]
        (RAW / sid).mkdir(parents=True, exist_ok=True)
        for y, m in MONTHS:
            dest = RAW / sid / f"{y}-{m:02d}.csv.gz"
            if not dest.exists():
                rows = month_rows(sid, y, m)
                buf = io.StringIO()
                w = csv.writer(buf); w.writerow(KEEP)
                for r in rows:
                    w.writerow([r.get(k, "") for k in KEEP])
                dest.write_bytes(gzip.compress(buf.getvalue().encode()))
                time.sleep(0.3)
                n = len(rows)
            else:
                n = sum(1 for _ in gzip.open(dest, "rt")) - 1
            manifest.append([sid, s["site_name"], f"{y}-{m:02d}", n, dt.date.today().isoformat()])
            print(s["site_name"], y, m, n, flush=True)
    with open(RAW / "manifest.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["site_id", "site_name", "month", "rows", "downloaded"])
        w.writerows(manifest)


if __name__ == "__main__":
    main()
