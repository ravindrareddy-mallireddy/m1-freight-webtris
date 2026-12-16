# M1 freight between J24 and J30

**Live interactive version:** https://m1-freight-j24-j30.vercel.app

**Question:** Where and when does freight on the M1 around Nottingham and Derby slow down, and what is that lost time worth?

## Findings (July 2025 to June 2026)
- HGVs are 21.3% of all vehicles counted: 24.6% on weekdays, 11.4% at weekends, and 50% at 03:00.
- Only 1.9% of quarter-hours average under 50 mph, but that adds up to an estimated **99,765 HGV delay hours**, about **3.4 minutes per HGV** caught in slow traffic.
- At the DfT value of time for goods vehicles (£89.09 per vehicle-hour) that is about **£8.9 million** a year.
- Delay peaks at 16:00, on Fridays and in November 2025. J24A-J25 and J28-J29 carry the most delay hours.

The full write-up, with what I would do about it, is in [`docs/one_page_writeup.md`](docs/one_page_writeup.md).

![Overview page of the Power BI report](docs/screenshots/01_overview.jpg)

## Data
- **National Highways WebTRIS API:** 15-minute vehicle counts by length class and average speed at 16 M1 monitoring sites, one per junction-to-junction section per direction. About 560,000 rows, summed to 138,180 hourly rows.
- **OpenStreetMap** (via Overpass): junction positions and motorway geometry, used to label sections and measure their road length. Copyright OpenStreetMap contributors, ODbL.
- **DfT TAG data book** v2.03, table A1.3.1: value of time for other goods vehicles, £86.48 at 2023 values, uplifted 1.5% a year to 2025.

## Method
1. Picked one mainline site per section and direction, nearest the section midpoint, with near-complete data. Dropped rows with a missing count or speed (1.4%).
2. Built an hourly fact table and a star schema (site, hour, date) with 22 DAX measures, written as TMDL text so the model is in version control.
3. **HGV** means a vehicle longer than 6.6 m. For each quarter-hour under 50 mph: delay hours = HGVs × section length × (1 / speed − 1 / 60 mph), with speed floored at 10 mph.
4. Checked every headline number in Power BI against an independent Python calculation (`docs/expected_values.md`).

More detail: [`docs/data_notes.md`](docs/data_notes.md). Measures: [`docs/dax_measures.md`](docs/dax_measures.md).

## Limits
- HGV is a length proxy, so coaches and large vans are included. Counts are detector passes, not unique vehicles.
- Delay is modelled from one detector's speed per section, not measured journey times. Variable speed limits on the smart motorway can look like congestion.
- The 60 mph reference is the HGV legal limit. Most lorries are limited to about 56 mph; using that cuts the delay by 8% (about £8.1 million).
- The cost covers lost HGV time only, not fuel, reliability or the goods carried.

## Report
Three pages built in Power BI Web: Overview, When and where, Weekday and cost. I built it on a free licence, so it can't be published to the web; the screenshots and the live site show it instead. `docs/windows_setup.md` is the Power BI Desktop route.

![When and where page](docs/screenshots/02_when_and_where.jpg)
![Weekday and cost page](docs/screenshots/03_weekday_and_cost.jpg)

## Layout
- `scripts/` numbered pipeline: find sites, road lengths, download, clean, build model, check model, make docs, build the workbook, build the web data
- `data/raw/` downloaded 15-minute reports, gzipped, one file per site-month
- `data/clean/` hourly fact table, site and hour dimensions, section lengths, data-quality log
- `powerbi/M1_Freight.SemanticModel/` the model as TMDL text files
- `docs/` write-up, data notes, DAX measures, expected test values, screenshots, Windows setup guide
- `site/` the live page: plain HTML, CSS and JavaScript with SVG charts, no build step. Serve it with `python3 -m http.server` from inside `site/`.

## Run it
```bash
python3 scripts/01_find_sites.py    # picks sites (needs internet; 10-20 minutes)
python3 scripts/01b_road_lengths.py # road length of each section from OpenStreetMap (needs internet)
python3 scripts/02_download.py      # downloads (resumable)
python3 scripts/03_clean.py
python3 scripts/04_build_tmdl.py
python3 scripts/05_check_model.py
python3 scripts/06_make_docs.py
python3 scripts/07_make_excel.py    # needs openpyxl; builds the workbook for Power BI Web
M1_WORKBOOK_URL=... python3 scripts/08_make_web_scripts.py OUTDIR   # TMDL scripts for the Web model editor
python3 scripts/09_make_site_data.py # site/data.js for the live page
```
Step 1 is slow because it probes candidate sites. The committed `data/clean/dim_site.csv` already holds the result.
