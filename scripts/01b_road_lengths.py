"""Road length of each junction-to-junction section, per carriageway, from OpenStreetMap.

1. Downloads the M1 motorway ways (highway=motorway, ref=M1) with their geometry from the Overpass API
   (ODbL licence) into data/raw/osm_m1_ways.json. The file is reused if it is already there.
2. Joins the ways into a graph. The two carriageways are separate connected pieces, so each direction
   gets its own piece, chosen by which piece lies closest to that direction's monitoring sites.
3. For each pair of consecutive junctions, snaps the OSM junction position to the nearest point on that
   carriageway and takes the shortest path along the road between the two points.

Output data/clean/section_lengths.csv (section, direction, road_km). Junction positions sit on the
slip roads, so each snap can be up to about 0.2 km off; over a section that is a few percent at most.
"""
import csv, heapq, json, math, pathlib, collections, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "osm_m1_ways.json"
OUT = ROOT / "data" / "clean"
QUERY = '[out:json][timeout:90];way["highway"="motorway"]["ref"~"^M1$"](52.78,-1.40,53.34,-1.18);out geom;'
HEADERS = {"User-Agent": "m1-freight-portfolio/1.0 (personal data project)"}
MIRRORS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]


def download():
    for attempt in range(3):
        for url in MIRRORS:
            try:
                req = urllib.request.Request(url, urllib.parse.urlencode({"data": QUERY}).encode(), headers=HEADERS)
                body = urllib.request.urlopen(req, timeout=150).read()
                json.loads(body)
                RAW.write_bytes(body)
                return
            except Exception as e:
                print("retry:", url, e)
                time.sleep(6 * (attempt + 1))
    raise SystemExit("Overpass unavailable")


def hav(a, b):
    p1, p2, dl = math.radians(a[0]), math.radians(b[0]), math.radians(b[1] - a[1])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


def shortest(adj, s, t):
    dist, pq = {s: 0.0}, [(0.0, s)]
    while pq:
        d, x = heapq.heappop(pq)
        if x == t:
            return d
        if d > dist[x]:
            continue
        for y, w in adj[x]:
            if d + w < dist.get(y, 1e9):
                dist[y] = d + w
                heapq.heappush(pq, (d + w, y))


def main():
    if not RAW.exists():
        RAW.parent.mkdir(parents=True, exist_ok=True)
        download()
    adj = collections.defaultdict(list)
    for e in json.loads(RAW.read_text())["elements"]:
        g = [(p["lat"], p["lon"]) for p in e["geometry"]]
        for a, b in zip(g, g[1:]):
            w = hav(a, b)
            adj[a].append((b, w)); adj[b].append((a, w))
    comp, k = {}, 0
    for n in adj:
        if n in comp:
            continue
        comp[n], stack = k, [n]
        while stack:
            x = stack.pop()
            for y, _ in adj[x]:
                if y not in comp:
                    comp[y] = k; stack.append(y)
        k += 1
    size = collections.Counter(comp.values())
    pieces = [c for c, n in size.items() if n > 200]
    assert len(pieces) == 2, f"expected two carriageways, found pieces of size {sorted(size.values())[-4:]}"
    sites = list(csv.DictReader(open(OUT / "dim_site.csv")))
    junc = [(r["junction"], (float(r["latitude"]), float(r["longitude"]))) for r in csv.DictReader(open(OUT / "junctions.csv"))]
    rows = []
    for direction in ("Northbound", "Southbound"):
        pts = [(float(s["latitude"]), float(s["longitude"])) for s in sites if s["direction"] == direction]
        mean_gap = {c: sum(min(hav(p, n) for n in adj if comp[n] == c) for p in pts) / len(pts) for c in pieces}
        piece = min(mean_gap, key=mean_gap.get)
        nodes = [n for n in adj if comp[n] == piece]
        snap = [min(nodes, key=lambda n: hav(n, p)) for _, p in junc]
        for (j1, _), (j2, _), a, b in zip(junc, junc[1:], snap, snap[1:]):
            rows.append((f"J{j1}-J{j2}", direction, round(shortest(adj, a, b), 3)))
    with open(OUT / "section_lengths.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["section", "direction", "road_km"]); w.writerows(rows)
    for r in rows:
        print(*r)


if __name__ == "__main__":
    main()
