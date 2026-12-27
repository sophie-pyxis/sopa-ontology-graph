---
title: Risks
updated: 2025-10-16
---
# Risks

| Id | Risk | How we would notice | What we do then | Owner |
|---|---|---|---|---|
| R-01 | Reefer Telemetry design is not accepted on 2025-10-21 | the design review ends without a go | hold a second review on 2025-10-24 | Principal Data Architect |
| R-02 | Repeated customs messages are counted twice | the daily count differs from the gateway's own count | stop the load, remove repeats, load again | Data Engineer |
| R-03 | A shipper sees another shipper's cargo | the test account for each shipper shows a foreign container | close Arrival Board until the rule is fixed | Principal Data Architect |
| R-04 | Berth Planner sends no file for three hours | Arrival Board shows the age of the last file in amber | call the vendor's desk; the page says how old the data is | Data Engineer |
