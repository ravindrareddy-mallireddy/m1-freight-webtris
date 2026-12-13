# M1 freight between J24 and J30

Power BI portfolio project 3 (the hardest of the three).

**Question:** Where and when does freight on the M1 around Nottingham and Derby slow down, and what does an hour of delay cost?

**Data**
- National Highways WebTRIS API: 15-minute traffic counts by vehicle length class, plus average speed, at 16 M1 monitoring sites (one per junction-to-junction section, per direction). July 2025 to June 2026.
- OpenStreetMap (via Overpass): junction positions, used to label sections. Copyright OpenStreetMap contributors, ODbL.

## Layout
- `scripts/` numbered pipeline: find sites, download, clean, build model, check model, make docs
- `data/raw/` downloaded 15-minute reports, gzipped, one file per site-month
- `data/clean/` hourly fact table, site and hour dimensions, data-quality log
- `powerbi/M1_Freight.SemanticModel/` the model as TMDL text files
- `docs/` data notes, DAX measures, expected test values, Windows setup guide, write-up template

## Run it
```bash
python3 scripts/01_find_sites.py   # picks sites (needs internet; 10-20 minutes)
python3 scripts/02_download.py     # downloads (resumable)
python3 scripts/03_clean.py
python3 scripts/04_build_tmdl.py
python3 scripts/05_check_model.py
python3 scripts/06_make_docs.py
```
Step 1 is slow because it probes candidate sites. The committed `data/clean/dim_site.csv` already holds the result.

## Status
- [x] Data downloaded and cleaned
- [x] Semantic model written (TMDL), checked statically
- [ ] Model loaded and tested in Power BI Desktop
- [ ] Report pages
- [ ] One-page write-up (`docs/writeup_template.md`)
- [ ] Cost assumptions replaced with sourced values (see `docs/data_notes.md`)

See `docs/windows_setup.md` for the Desktop build steps.
