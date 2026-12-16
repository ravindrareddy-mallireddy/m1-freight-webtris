# Data notes

## Sources
- **WebTRIS API** (National Highways), `reports/{start}/to/{end}/Daily`: 15-minute rows per site with counts in four vehicle-length classes, speed bands, average speed and total volume. Check National Highways' current terms of use before republishing the raw data.
- **Junction positions**: OpenStreetMap `highway=motorway_junction` nodes via Overpass API, queried 2026-12-13. Each junction has two nodes (one per carriageway), averaged. Copyright OpenStreetMap contributors, ODbL.

## Choices
- **Window:** July 2025 to June 2026 (365 days). WebTRIS returned no data for these sites after about June 2026 when this was built.
- **Sites:** active M1 sites between J24 and J30 whose name ends in `A` or `B` (assumed mainline; letters J, K, L, M assumed to be slip roads). One site per section per direction, chosen nearest the section midpoint among those with real values in at least 11 of 12 monthly probe weeks. 16 sites, 8 sections.
- **Sections:** J24-J24A, J24A-J25, J25-J26, J26-J27, J27-J28, J28-J29, J29-J29A, J29A-J30.
- **HGV (proxy):** vehicles longer than 660 cm (661-1160 plus 1160+). Length is not vehicle type: coaches and large vans are included.
- **Large HGV (proxy):** vehicles over 1160 cm, typically articulated lorries.
- **Slow quarter-hour:** average speed below 50 mph. The threshold is a judgement. Variable speed limits on smart motorway sections also produce slow readings that are not congestion.
- **Hourly fact:** quarter-hours are summed to the hour. `speed_x_vehicles` allows a volume-weighted average speed.

## Quality
- Rows with a missing count or speed were dropped (about 1.4% overall, up to 5.4% at one site). Site completeness runs from 94.6% to 99.4% of the 8,760 hours (`data/clean/data_quality.csv`).
- About 1.6% of rows have length classes that differ from the total by 1 or 2 vehicles, 0.004% of volume. Ignored.
- Bank holidays are not treated specially. They count as weekdays when they fall on a weekday.

## Delay and cost model
- **Delay hours.** For each slow quarter-hour, HGVs × section length (miles) × (1 / max(speed, 10 mph) − 1 / 60 mph). The 60 mph reference is the statutory HGV motorway limit. Quarter-hours at or above 50 mph add nothing. The calculation is done in `scripts/03_clean.py` and stored as `hgv_delay_hours` on the hourly fact.
- **Section length.** The road distance along each carriageway between consecutive junctions, from OpenStreetMap motorway geometry (`scripts/01b_road_lengths.py`, stored per site as `dim_site[section_km]`). Over the whole stretch it is 3.6% longer than the straight line between junctions (1 to 6% by section). Junction positions sit on slip roads, so each length can be off by a few percent.
- **Value of time.** Taken from the DfT TAG data book, table A1.3.1 (v2.03, May 2026): £86.48 per hour for other goods vehicles, 2023 prices and values, uplifted at the 1.5% a year the table sets, which gives £89.09 for 2025. I read it from the data book spreadsheet itself. A DfT forthcoming-change notice proposes a new uprating method; its 2026 figures (£87.29 existing, £86.93 new, 2023 prices) are 2 to 2.5% below the value I use.
- **Result.** 99,765 HGV delay hours, 3.4 minutes per HGV in slow traffic, £8.9 million over the year. The measure `Value of HGV Time (GBP per hour)` holds the rate, so it is one place to change.

## Limits to state in the write-up
- Counts are at detectors, not unique vehicles. A lorry passing several sites is counted at each.
- HGV is a length proxy. Slow-traffic delay is modelled from speed and volume, not measured journey times.
- The cost covers HGV time only, and is an estimate: section lengths are road distances with a few percent of error.
- Variable speed limits can look like congestion in this data.
- The 60 mph reference is the legal limit, but most HGVs are limited to about 56 mph. With 56 mph as the reference the total falls by 8%, to 91,456 delay hours (£8.1 million).
- Delay is only counted below 50 mph, so slowdowns between 50 and 60 mph add nothing. The speed at one detector is applied to the whole section.
- One site per section stands in for the whole section.
