# One-page write-up (fill in after the report is built)

**1. Title and one line** — Where and when does M1 freight slow down between J24 and J30?

**2. Why it matters** — Two sentences: who cares (freight operators, warehouses near East Midlands Gateway at J24, National Highways) and what decision it informs.

**3. The data** — WebTRIS 15-minute counts, 16 sites, July 2025 to June 2026, about 560,000 raw rows aggregated to 138,180 hourly rows. Downloaded 2026-12-13. Rows with missing values dropped (about 1.4%). Junction positions from OpenStreetMap.

**4. What I did** — (max 3 bullets: chose sites by probing data completeness; built an hourly fact and a star schema; wrote measures for HGV share, slow share and a cost model.)

**5. What I found** — Three findings, each with a number from your report. Numbers already confirmed in Python: HGV share is about 50% at 03:00 and about 14% at 17:00; weekday HGV share 24.6% vs weekend 11.4%. Add the worst three sites and the slow-traffic share from the finished report.

**6. What I would do about it** — Two actions a manager could take next week.

**7. What is weak** — The delay cost depends on two placeholder assumptions; HGV is a length proxy; detector counts are not unique vehicles; one site stands for each section. State them plainly.

**8. Link and contact** — Dashboard link or PDF, your name.
