# M1 freight between J24 and J30

**Live interactive version:** https://data-projects-showcase.vercel.app/freight (explore the traffic data in the browser). The code for it is in `site/`: plain HTML, CSS and JavaScript with SVG charts, no build step. Open `site/index.html` through any static server, for example `python3 -m http.server` inside that folder.

Power BI portfolio project 3 of 3. A one-page write-up is in `docs/one_page_writeup.md`.

**Question:** Where and when does freight on the M1 around Nottingham and Derby slow down, and what does an hour of delay cost?

**Data**
- National Highways WebTRIS API: 15-minute traffic counts by vehicle length class, plus average speed, at 16 M1 monitoring sites (one per junction-to-junction section, per direction). July 2025 to June 2026.
- OpenStreetMap (via Overpass): junction positions, used to label sections. Copyright OpenStreetMap contributors, ODbL.

## Layout
- `scripts/` numbered pipeline: find sites, download, clean, build model, check model, make docs
- `data/raw/` downloaded 15-minute reports, gzipped, one file per site-month
- `data/clean/` hourly fact table, site and hour dimensions, data-quality log
- `powerbi/M1_Freight.SemanticModel/` the model as TMDL text files
- `docs/` write-up, data notes, DAX measures, expected test values, screenshots, Windows setup guide

## Run it
```bash
python3 scripts/01_find_sites.py   # picks sites (needs internet; 10-20 minutes)
python3 scripts/01b_road_lengths.py # road length of each section from OpenStreetMap (needs internet)
python3 scripts/02_download.py     # downloads (resumable)
python3 scripts/03_clean.py
python3 scripts/04_build_tmdl.py
python3 scripts/05_check_model.py
python3 scripts/06_make_docs.py
python3 scripts/07_make_excel.py   # needs openpyxl; builds the workbook for Power BI Web
M1_WORKBOOK_URL=... python3 scripts/08_make_web_scripts.py OUTDIR   # TMDL scripts for the Web model editor
```
Step 1 is slow because it probes candidate sites. The committed `data/clean/dim_site.csv` already holds the result.

## Status
- [x] Data downloaded and cleaned
- [x] Semantic model written (TMDL) and checked statically
- [x] Model built and tested in Power BI Web; headline numbers match an independent Python check
- [x] Report: three pages (Overview, When and where, Weekday and cost), screenshots in `docs/screenshots/`
- [x] One-page write-up (`docs/one_page_writeup.md`)
- [x] Cost value sourced from DfT (see `docs/data_notes.md`)

![Overview](docs/screenshots/01_overview.jpg)
![When and where](docs/screenshots/02_when_and_where.jpg)
![Weekday and cost](docs/screenshots/03_weekday_and_cost.jpg)

I built the report in Power BI Web on a free licence, so it can't be published to the web. `docs/windows_setup.md` is the Desktop route.
