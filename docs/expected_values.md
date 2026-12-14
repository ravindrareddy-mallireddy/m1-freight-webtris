# Expected values for testing the DAX

Computed directly from `data/clean/fact_traffic_hourly.csv` with Python, independent of the model. With no filters applied, the model must show:

| Measure | Expected |
|---|---:|
| Vehicles | 356,587,870 |
| HGVs | 76,115,803 |
| HGV Share | 21.3% |
| Slow Share of Quarter-Hours | 1.90% |
| HGVs In Slow Traffic | 1,748,449 |
| Weekday HGV Share | 24.6% |
| Weekend HGV Share | 11.4% |
| HGV Delay Hours | 96,303 |
| Avg Delay per Slow HGV (min) | 3.3 |
| HGV Delay Cost (GBP, at £89.09/h) | £8,579,634 |
| HGV Delay Cost per Month (12 months) | £714,970 |

HGV share by hour (all sites, all days):

| Hour | HGV Share |
|---|---:|
| 03:00 | 50.0% |
| 08:00 | 21.4% |
| 12:00 | 20.9% |
| 17:00 | 14.2% |
| 22:00 | 24.9% |

Top 3 sites by HGVs In Slow Traffic (should rank 1 to 3):

| Rank | Site | HGVs In Slow Traffic |
|---|---|---:|
| 1 | M1/3862B | 162,379 |
| 2 | M1/4315B | 160,111 |
| 3 | M1/3902B | 159,327 |
