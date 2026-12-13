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

## Assumed Delay Minutes per Slow HGV

```dax
Assumed Delay Minutes per Slow HGV = 3
```
- Format: `0.0`  |  Display folder: Cost model  |  PLACEHOLDER ASSUMPTION. Minutes of delay per HGV that passes in a slow quarter-hour. Replace with a sourced or measured value before publishing.

## Assumed Value per HGV Hour (GBP)

```dax
Assumed Value per HGV Hour (GBP) = 40
```
- Format: `#,0.00`  |  Display folder: Cost model  |  PLACEHOLDER ASSUMPTION. Replace with a sourced figure (for example from DfT TAG data book) before publishing.

## HGV Delay Hours

```dax
HGV Delay Hours = [HGVs In Slow Traffic] * [Assumed Delay Minutes per Slow HGV] / 60
```
- Format: `#,0`  |  Display folder: Cost model

## HGV Delay Cost (GBP)

```dax
HGV Delay Cost (GBP) = [HGV Delay Hours] * [Assumed Value per HGV Hour (GBP)]
```
- Format: `£#,0`  |  Display folder: Cost model  |  Illustrative: depends entirely on the two assumptions above.

## HGV Delay Cost per Month (GBP)

```dax
HGV Delay Cost per Month (GBP) = DIVIDE([HGV Delay Cost (GBP)], [Months In View])
```
- Format: `£#,0`  |  Display folder: Cost model

## Site Rank by HGVs In Slow Traffic

```dax
Site Rank by HGVs In Slow Traffic = RANKX(ALL(dim_site[site_name]), [HGVs In Slow Traffic], , DESC, DENSE)
```
- Format: `0`  |  Display folder: Ranking  |  1 = site with the most HGVs in slow traffic.
