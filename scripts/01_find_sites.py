"""Pick M1 mainline monitoring sites between junctions 24 and 30.

1. Junction positions come from OpenStreetMap via the Overpass API (ODbL licence).
   Each junction has two nodes (one per direction), so the position is their mean.
2. Candidate sites come from the WebTRIS /sites list: active M1 sites whose name ends in A or B
   (assumed mainline; letters J, K, L, M are treated as slip roads and dropped).
3. For each section (between consecutive junctions) and each direction, probe candidates nearest
   the section midpoint and keep the first one with real values in at least 11 of 12 monthly probe
   weeks across the study window.

Outputs data/clean/junctions.csv and data/clean/dim_site.csv.
"""
import csv, json, pathlib, re, sys, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "clean"
OUT.mkdir(parents=True, exist_ok=True)
API = "https://webtris.nationalhighways.co.uk/api/v1.0"
UA = {"User-Agent": "Mozilla/5.0"}
OVERPASS_UA = {"User-Agent": "m1-freight-portfolio/1.0 (personal data project)"}
JUNCTIONS = ["24", "24A", "25", "26", "27", "28", "29", "29A", "30"]
# One probe week (8th to 14th) in each month of the study window, July 2025 to June 2026.
PROBE_WEEKS = [(f"08{m:02d}{y}", f"14{m:02d}{y}") for y, m in [(2025, m) for m in range(7, 13)] + [(2026, m) for m in range(1, 7)]]
MIN_WEEK_COMPLETE = 0.95   # share of the week's 672 quarter-hours that must hold real values
MIN_WEEKS_OK = 11          # of the 12 probe weeks


def fetch(url, data=None, tries=7, ua=UA):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=ua)
            body = urllib.request.urlopen(req, timeout=120).read()
            return body
        except OSError as e:
            if i == tries - 1:
                raise
            print(f"retry {i + 1}: {e}", file=sys.stderr)
            time.sleep(4 * (i + 1))


def junctions():
    q = ('[out:json][timeout:60];node["highway"="motorway_junction"]["ref"~"^(2[3-9]|30)A?$"]'
         "(52.70,-1.55,53.40,-1.10);out body;")
    d = json.loads(fetch("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode(), ua=OVERPASS_UA))
    pts = {}
    for e in d["elements"]:
        pts.setdefault(e["tags"]["ref"], []).append((e["lat"], e["lon"]))
    out = []
    for ref in JUNCTIONS:
        p = pts[ref]
        out.append((ref, sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p), len(p)))
    return out


def probe(site_id):
    """Count probe weeks where at least MIN_WEEK_COMPLETE of the 672 quarter-hours hold real values.

    A row only counts if it has a vehicle total and an average speed. WebTRIS returns rows with
    empty values when a detector is down, so a bare row count would wrongly pass.
    """
    ok = 0
    for s, e in PROBE_WEEKS:
        url = f"{API}/reports/{s}/to/{e}/Daily?sites={site_id}&page=1&page_size=1000"
        try:
            body = fetch(url)
            if not body:
                continue
            rows = json.loads(body)["Rows"]
            good = sum(1 for r in rows if r.get("Total Volume", "").strip() and r.get("Avg mph", "").strip())
            if good >= 672 * MIN_WEEK_COMPLETE:
                ok += 1
        except Exception:
            pass
    return ok


def main():
    js = junctions()
    with open(OUT / "junctions.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["junction", "latitude", "longitude", "osm_nodes"])
        w.writerows((r, round(a, 5), round(b, 5), n) for r, a, b, n in js)
    sites = json.loads(fetch(f"{API}/sites"))["sites"]
    cands = []
    for s in sites:
        m = re.fullmatch(r"M1/(\d{4})([AB])", s["Name"])
        if m and s["Status"] == "Active" and js[0][1] <= s["Latitude"] <= js[-1][1] and -1.45 <= s["Longitude"] <= -1.15:
            direction = s["Description"].rsplit(";", 1)[-1].strip()
            if direction in ("Northbound", "Southbound"):
                cands.append({**s, "direction": direction})
    print(f"{len(cands)} candidate mainline sites between J24 and J30")
    rows = []
    for i in range(len(js) - 1):
        (r0, a0, _, _), (r1, a1, _, _) = js[i], js[i + 1]
        mid = (a0 + a1) / 2
        for direction in ("Northbound", "Southbound"):
            pool = sorted((c for c in cands if a0 <= c["Latitude"] < a1 and c["direction"] == direction),
                          key=lambda c: abs(c["Latitude"] - mid))
            chosen = None
            for c in pool[:12]:
                if probe(c["Id"]) >= MIN_WEEKS_OK:
                    chosen = c
                    break
            label = f"J{r0}-J{r1} {direction}"
            if chosen:
                rows.append([chosen["Id"], chosen["Name"], direction, f"J{r0}-J{r1}", i + 1, round(chosen["Latitude"], 5), round(chosen["Longitude"], 5)])
                print(label, "->", chosen["Name"])
            else:
                print(label, "-> NO SITE with full data (pool of", len(pool), ")")
    with open(OUT / "dim_site.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["site_id", "site_name", "direction", "section", "section_order", "latitude", "longitude"])
        w.writerows(rows)
    print(len(rows), "sites written")


if __name__ == "__main__":
    main()
