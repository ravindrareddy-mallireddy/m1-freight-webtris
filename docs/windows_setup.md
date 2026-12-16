# Windows setup: build the report in Power BI Desktop

Power BI Desktop is free and runs only on Windows. A free licence is enough to build and save the report locally.

## 1. Get the project
```powershell
git clone https://github.com/ravindrareddy-mallireddy/m1-freight-webtris.git
```
The cleaned data is in `data\clean\` already.

## 2. Load the data
**Home → Get data → Text/CSV**, load `fact_traffic_hourly.csv`, `dim_site.csv`, `dim_hour.csv`. Check types: `date` is Date, `hour` and the counts are Whole number, `latitude`/`longitude` are Decimal.

## 3. Date table
**Modeling → New table**, paste:
```dax
dim_date =
ADDCOLUMNS(
    CALENDAR(DATE(2025, 7, 1), DATE(2026, 6, 30)),
    "Year", YEAR([Date]),
    "Month Number", MONTH([Date]),
    "Month Name", FORMAT([Date], "mmm"),
    "Month Label", FORMAT([Date], "mmm yyyy"),
    "Month Index", YEAR([Date]) * 12 + MONTH([Date]),
    "Day Number", WEEKDAY([Date], 2),
    "Day Name", FORMAT([Date], "ddd"),
    "Day Type", IF(WEEKDAY([Date], 2) > 5, "Weekend", "Weekday")
)
```
Mark it as a date table on `Date`. Sort `Month Label` by `Month Index`, `Day Name` by `Day Number`, `dim_hour[hour_label]` by `hour`, `dim_site[section]` by `section_order`. Set `dim_site[latitude]` and `[longitude]` data categories to Latitude and Longitude. Turn off Auto date/time in options.

## 4. Relationships (many-to-one, single direction)
| From | To |
|---|---|
| `fact_traffic_hourly[date]` | `dim_date[Date]` |
| `fact_traffic_hourly[site_id]` | `dim_site[site_id]` |
| `fact_traffic_hourly[hour]` | `dim_hour[hour]` |

## 5. Measures
Paste each from `docs/dax_measures.md`, in order.

## 6. Check the numbers
With no filters, a card for each measure must match `docs/expected_values.md` (for example Vehicles 356,587,870 and HGV Share 21.3%). If they don't, check the column types and relationships before building any visuals.

## 7. Report pages
1. **When:** line chart of `HGV Share` by `dim_hour[hour_label]`, split by `dim_site[direction]`.
2. **Where:** map of sites sized by `HGVs In Slow Traffic`, plus a bar of the worst sites using `Site Rank by HGVs In Slow Traffic` as a top-3 filter.
3. **Weekday vs weekend:** clustered column of `HGV Share` by `dim_date[Day Type]`, and by hour.
4. **Cost:** `HGV Delay Cost per Month (GBP)` by site, with the value of HGV time (£89.09 per hour, DfT) shown on the page.

## 8. Save and share
Save as `powerbi\M1_Freight.pbix`. Export PDF and screenshots. Public sharing needs a Pro licence.
