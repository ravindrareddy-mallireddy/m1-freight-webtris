"""Write the semantic model as TMDL files under powerbi/M1_Freight.SemanticModel."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from tmdl_lib import Model

ROOT = pathlib.Path(__file__).resolve().parent.parent
m = Model(ROOT / "powerbi", "M1_Freight")
I, S, D = "int64", "string", "double"
MI, MT, MN = "Int64.Type", "type text", "type number"

m.csv_table("fact_traffic_hourly", "fact_traffic_hourly.csv",
            [("site_id", S, MT), ("date", "dateTime", "type date"), ("hour", I, MI), ("vehicles", I, MI), ("hgv", I, MI),
             ("hgv_large", I, MI), ("speed_x_vehicles", I, MI), ("intervals", I, MI), ("slow_intervals", I, MI),
             ("hgv_slow", I, MI), ("vehicles_slow", I, MI), ("hgv_delay_hours", D, MN)],
            hidden_cols={c for c in ["site_id", "date", "hour", "vehicles", "hgv", "hgv_large", "speed_x_vehicles", "intervals", "slow_intervals", "hgv_slow", "vehicles_slow", "hgv_delay_hours"]},
            formats={"date": "dd mmm yyyy"})
m.csv_table("dim_site", "dim_site.csv",
            [("site_id", S, MT), ("site_name", S, MT), ("direction", S, MT), ("section", S, MT), ("section_order", I, MI),
             ("latitude", D, MN), ("longitude", D, MN), ("section_km", D, MN)],
            keys={"site_id"}, hidden_cols={"section_order"}, sorts={"section": "section_order"},
            categories={"latitude": "Latitude", "longitude": "Longitude"}, formats={"latitude": "0.00000", "longitude": "0.00000"})
m.csv_table("dim_hour", "dim_hour.csv", [("hour", I, MI), ("hour_label", S, MT), ("period", S, MT)],
            keys={"hour"}, sorts={"hour_label": "hour"}, hidden_cols={"hour"})
m.calc_table("dim_date", """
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
)""", [m.calc_col("Date", "dateTime", "dd mmm yyyy", key=True), m.calc_col("Year", "int64", "0"),
       m.calc_col("Month Number", "int64", "0", hidden=True), m.calc_col("Month Name", "string", sort="Month Number"),
       m.calc_col("Month Label", "string", sort="Month Index"), m.calc_col("Month Index", "int64", "0", hidden=True),
       m.calc_col("Day Number", "int64", "0", hidden=True), m.calc_col("Day Name", "string", sort="Day Number"),
       m.calc_col("Day Type", "string")], table_props="    dataCategory: Time\n")

F = "fact_traffic_hourly"
m.measures_table([
 ("Vehicles", f"SUM({F}[vehicles])", "#,0", "Traffic", "All vehicles counted."),
 ("HGVs", f"SUM({F}[hgv])", "#,0", "Traffic", "Proxy: vehicles longer than 660 cm (661-1160 plus 1160+). Counted by length, so includes some coaches and large vans."),
 ("Large HGVs", f"SUM({F}[hgv_large])", "#,0", "Traffic", "Proxy for articulated lorries: vehicles over 1160 cm."),
 ("HGV Share", "DIVIDE([HGVs], [Vehicles])", "0.0%", "Traffic", None),
 ("Large HGV Share", "DIVIDE([Large HGVs], [Vehicles])", "0.0%", "Traffic", None),
 ("Avg Speed (mph)", f"DIVIDE(SUM({F}[speed_x_vehicles]), [Vehicles])", "0.0", "Speed", "Volume-weighted average of the quarter-hour average speeds."),
 ("Slow Share of Quarter-Hours", f"DIVIDE(SUM({F}[slow_intervals]), SUM({F}[intervals]))", "0.0%", "Speed", "Share of 15-minute periods with average speed under 50 mph."),
 ("HGVs In Slow Traffic", f"SUM({F}[hgv_slow])", "#,0", "Speed", "HGVs counted during quarter-hours averaging under 50 mph."),
 ("HGV Slow Share", "DIVIDE([HGVs In Slow Traffic], [HGVs])", "0.00%", "Speed", None),
 ("Days In View", f"DISTINCTCOUNT({F}[date])", "#,0", "Helpers", None),
 ("Months In View", "DISTINCTCOUNT(dim_date[Month Index])", "#,0", "Helpers", None),
 ("HGVs per Day", "DIVIDE([HGVs], [Days In View])", "#,0", "Traffic", None),
 ("Weekday HGV Share", 'CALCULATE([HGV Share], dim_date[Day Type] = "Weekday")', "0.0%", "Weekday vs weekend", None),
 ("Weekend HGV Share", 'CALCULATE([HGV Share], dim_date[Day Type] = "Weekend")', "0.0%", "Weekday vs weekend", None),
 ("Weekend minus Weekday HGV Share", "[Weekend HGV Share] - [Weekday HGV Share]", "+0.0%;-0.0%;0.0%", "Weekday vs weekend", "Percentage points; negative means freight is a smaller share of weekend traffic."),
 ("HGV Delay Hours", f"SUM({F}[hgv_delay_hours])", "#,0", "Delay and cost", "Estimated hours lost by HGVs in quarter-hours slower than 50 mph: HGVs x section length x (1/speed - 1/60 mph). Section length is the road distance from OpenStreetMap; speeds under 10 mph count as 10."),
 ("Avg Delay per Slow HGV (min)", "DIVIDE([HGV Delay Hours] * 60, [HGVs In Slow Traffic])", "0.0", "Delay and cost", "Modelled from detector speeds and section length, not assumed."),
 ("Value of HGV Time (GBP per hour)", "89.09", "£#,0.00", "Delay and cost", "DfT TAG value of travel time for OGVs, table A1.3.1 v2.03: £86.48 at 2023 values, uplifted 1.5% a year to 2025 (combined OGV figure, covers driver, vehicle and goods time). See docs/data_notes.md for the source."),
 ("HGV Delay Cost (GBP)", "[HGV Delay Hours] * [Value of HGV Time (GBP per hour)]", "£#,0.0", "Delay and cost", "Estimate. Depends on the 50 mph slow threshold and the 60 mph reference speed."),
 ("HGV Delay Cost per Month (GBP)", "DIVIDE([HGV Delay Cost (GBP)], [Months In View])", "£#,0", "Delay and cost", None),
 ("HGV Delay Hours per Km", "DIVIDE([HGV Delay Hours], SUM(dim_site[section_km]))", "#,0", "Delay and cost", "Delay hours divided by the km of road in view (each direction counted separately), so short and long sections can be compared."),
 ("Site Rank by HGVs In Slow Traffic", "RANKX(ALL(dim_site[site_name]), [HGVs In Slow Traffic], , DESC, DENSE)", "0", "Ranking", "1 = site with the most HGVs in slow traffic."),
])
m.finish([
    ("fact_to_dim_date", f"{F}.date", "dim_date.Date"),
    ("fact_to_dim_site", f"{F}.site_id", "dim_site.site_id"),
    ("fact_to_dim_hour", f"{F}.hour", "dim_hour.hour"),
], "C:\\path\\to\\m1-freight-webtris\\data\\clean\\")
print("written", ", ".join(m.tables))
