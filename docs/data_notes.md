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

## Limits to state in the write-up
- Counts are at detectors, not unique vehicles. A lorry passing several sites is counted at each.
- Slow-traffic HGV counts are a **proxy** for delay, not a measured delay.
- **The cost model rests on two placeholder assumptions** (`Assumed Delay Minutes per Slow HGV` = 3, `Assumed Value per HGV Hour (GBP)` = 40). They are not sourced. Replace them with documented values (for example DfT TAG data book) before quoting any cost.
- One site per section stands in for the whole section.
