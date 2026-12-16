# DAX measures (copy and paste)

Generated from the TMDL model, so it matches `powerbi/`. In Power BI Desktop choose **Home → New measure**, paste one block, press Enter.
**Create them in the order shown**: later measures use earlier ones. Then set Format and Display folder from the line under each block.

## Vehicles

```dax
Vehicles = SUM(fact_traffic_hourly[vehicles])
```
- Format: `#,0`  |  Display folder: Traffic  |  All vehicles counted.

## HGVs

```dax
HGVs = SUM(fact_traffic_hourly[hgv])
```
- Format: `#,0`  |  Display folder: Traffic  |  Proxy: vehicles longer than 660 cm (661-1160 plus 1160+). Counted by length, so includes some coaches and large vans.

## Large HGVs

```dax
Large HGVs = SUM(fact_traffic_hourly[hgv_large])
```
- Format: `#,0`  |  Display folder: Traffic  |  Proxy for articulated lorries: vehicles over 1160 cm.

## HGV Share

```dax
HGV Share = DIVIDE([HGVs], [Vehicles])
```
- Format: `0.0%`  |  Display folder: Traffic

## Large HGV Share

```dax
Large HGV Share = DIVIDE([Large HGVs], [Vehicles])
```
- Format: `0.0%`  |  Display folder: Traffic

## Avg Speed (mph)

```dax
Avg Speed (mph) = DIVIDE(SUM(fact_traffic_hourly[speed_x_vehicles]), [Vehicles])
```
- Format: `0.0`  |  Display folder: Speed  |  Volume-weighted average of the quarter-hour average speeds.

## Slow Share of Quarter-Hours

```dax
Slow Share of Quarter-Hours = DIVIDE(SUM(fact_traffic_hourly[slow_intervals]), SUM(fact_traffic_hourly[intervals]))
```
- Format: `0.0%`  |  Display folder: Speed  |  Share of 15-minute periods with average speed under 50 mph.

## HGVs In Slow Traffic

```dax
HGVs In Slow Traffic = SUM(fact_traffic_hourly[hgv_slow])
```
- Format: `#,0`  |  Display folder: Speed  |  HGVs counted during quarter-hours averaging under 50 mph.

## HGV Slow Share

```dax
HGV Slow Share = DIVIDE([HGVs In Slow Traffic], [HGVs])
```
- Format: `0.00%`  |  Display folder: Speed

## Days In View

```dax
Days In View = DISTINCTCOUNT(fact_traffic_hourly[date])
```
- Format: `#,0`  |  Display folder: Helpers

## Months In View

```dax
Months In View = DISTINCTCOUNT(dim_date[Month Index])
```
- Format: `#,0`  |  Display folder: Helpers

## HGVs per Day

```dax
HGVs per Day = DIVIDE([HGVs], [Days In View])
```
- Format: `#,0`  |  Display folder: Traffic

## Weekday HGV Share

```dax
Weekday HGV Share = CALCULATE([HGV Share], dim_date[Day Type] = "Weekday")
```
- Format: `0.0%`  |  Display folder: Weekday vs weekend

## Weekend HGV Share

```dax
Weekend HGV Share = CALCULATE([HGV Share], dim_date[Day Type] = "Weekend")
```
- Format: `0.0%`  |  Display folder: Weekday vs weekend

## Weekend minus Weekday HGV Share

```dax
Weekend minus Weekday HGV Share = [Weekend HGV Share] - [Weekday HGV Share]
```
- Format: `+0.0%;-0.0%;0.0%`  |  Display folder: Weekday vs weekend  |  Percentage points; negative means freight is a smaller share of weekend traffic.

## HGV Delay Hours

```dax
HGV Delay Hours = SUM(fact_traffic_hourly[hgv_delay_hours])
```
- Format: `#,0`  |  Display folder: Delay and cost  |  Estimated hours lost by HGVs in quarter-hours slower than 50 mph: HGVs x section length x (1/speed - 1/60 mph). Section length is the road distance from OpenStreetMap; speeds under 10 mph count as 10.

## Avg Delay per Slow HGV (min)

```dax
Avg Delay per Slow HGV (min) = DIVIDE([HGV Delay Hours] * 60, [HGVs In Slow Traffic])
```
- Format: `0.0`  |  Display folder: Delay and cost  |  Modelled from detector speeds and section length, not assumed.

## Value of HGV Time (GBP per hour)

```dax
Value of HGV Time (GBP per hour) = 89.09
```
- Format: `£#,0.00`  |  Display folder: Delay and cost  |  DfT TAG value of travel time for OGVs, table A1.3.1 v2.03: £86.48 at 2023 values, uplifted 1.5% a year to 2025 (combined OGV figure, covers driver, vehicle and goods time). See docs/data_notes.md for the source.

## HGV Delay Cost (GBP)

```dax
HGV Delay Cost (GBP) = [HGV Delay Hours] * [Value of HGV Time (GBP per hour)]
```
- Format: `£#,0.0`  |  Display folder: Delay and cost  |  Estimate. Depends on the 50 mph slow threshold and the 60 mph reference speed.

## HGV Delay Cost per Month (GBP)

```dax
HGV Delay Cost per Month (GBP) = DIVIDE([HGV Delay Cost (GBP)], [Months In View])
```
- Format: `£#,0`  |  Display folder: Delay and cost

## HGV Delay Hours per Km

```dax
HGV Delay Hours per Km = DIVIDE([HGV Delay Hours], SUM(dim_site[section_km]))
```
- Format: `#,0`  |  Display folder: Delay and cost  |  Delay hours divided by the km of road in view (each direction counted separately), so short and long sections can be compared.

## Site Rank by HGVs In Slow Traffic

```dax
Site Rank by HGVs In Slow Traffic = RANKX(ALL(dim_site[site_name]), [HGVs In Slow Traffic], , DESC, DENSE)
```
- Format: `0`  |  Display folder: Ranking  |  1 = site with the most HGVs in slow traffic.
