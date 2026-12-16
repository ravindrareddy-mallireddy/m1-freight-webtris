# Where and when does M1 freight slow down between J24 and J30?

**Why it matters.** Freight operators, warehouses near East Midlands Gateway (J24) and National Highways all care when lorries lose time on this stretch. The answer tells a transport planner which hours and which junction-to-junction sections to look at first.

**The data.** National Highways WebTRIS 15-minute counts and average speeds at 16 monitoring sites (one per section per direction, J24 to J30), July 2025 to June 2026. About 560,000 raw rows became 138,180 hourly rows. Rows with a missing value (about 1.4%) were dropped. Junction positions come from OpenStreetMap. I downloaded the data on 2026-12-13.

**What I did.**
- Chose the sites by probing monthly data completeness, then built an hourly fact table and a small star schema (site, hour, date).
- Wrote 22 DAX measures for HGV share, slow share and delay. A slow quarter-hour is an average speed under 50 mph. HGV delay hours = HGVs × section length × (1/actual speed − 1/60 mph), for slow quarter-hours only.
- Valued the delay at the DfT TAG value of time for other goods vehicles, £89.09 per vehicle-hour (2023 prices, uplifted to 2025 values). Built the report in Power BI Web and checked every headline number against an independent Python calculation.

![Overview](screenshots/01_overview.jpg)
![When and where](screenshots/02_when_and_where.jpg)
![Weekday and cost](screenshots/03_weekday_and_cost.jpg)

**What I found.**
1. **Freight is not evenly spread through the day.** HGVs are 21.3% of detector counts (76.1 million of 356.6 million), 24.6% on weekdays and 11.4% at weekends. The share peaks at 50% at 03:00 and falls to 14% at 17:00.
2. **Delay is small in share but large in hours.** Only 1.9% of quarter-hours are slow, but that is 99,765 HGV delay hours, about 3.4 minutes per HGV caught in slow traffic, worth roughly £8.9 million (£0.74 million a month). It peaks at 16:00 (11,501 hours), on Fridays (23,668 hours against 2,711 on Saturdays), and in November 2025 (12,562 hours against 5,410 in February 2026).
3. **Two sections carry the most delay.** J24A-J25 southbound has the most (11,081 hours), with J28-J29 northbound (10,909) and J24A-J25 northbound (10,639) close behind. The short J24-J24A section is slow most often (3.0% northbound, 3.1% southbound of quarter-hours), but at about 1.5 km it adds few delay hours.

**What I would do about it.**
- Move flexible deliveries out of 15:00 to 18:00 and off Fridays where the schedule allows. That removes the hours with the most delay.
- Ask National Highways what was happening in November 2025 and on the J24A-J25 approach to the Gateway, before any investment case is written.

**What is weak.**
- HGV is a length proxy (over 660 cm), so coaches and large vans are in. Detector counts are not unique vehicles.
- One site stands in for each section, and section length is the road distance between junctions along that carriageway, from OpenStreetMap. Junction positions sit on the slip roads, so each length can be off by a few percent. The delay and cost are estimates, not a precise figure.
- The model uses a 60 mph free-flow reference (the HGV motorway limit). Most HGVs are limited to about 56 mph; with that reference the delay falls by 8%, to about £8.1 million. Variable speed limits on smart motorway sections also give slow readings that are not congestion, and I cannot tell the two apart. This may explain the second bump at 21:00 to 22:00.
- The £89.09 is £86.48 from TAG data book table A1.3.1 (v2.03) uplifted by 1.5% a year to 2025, as the data book directs. I checked it against the data book itself. DfT has proposed a new uprating method; its 2026 figures are 2 to 2.5% below this. The value covers lost HGV time only, not fuel, reliability or the cost to the goods carried.
- The report lives in Power BI Web on a free licence, so it can't be published. Screenshots are in `docs/screenshots/`.

**Contact.** Ravindra Reddy Mallireddy. Code, model and method: this repository.
