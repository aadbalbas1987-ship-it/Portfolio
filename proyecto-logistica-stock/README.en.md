# Brújula Hogar · Replenishment & distribution lab

[Español](README.md) · **English**

An entirely fictional retailer with five branches, one distribution center, four SKUs and two vehicles. This is a reproducible decision model, not a purchase, shipping or pricing system. No real business records or routes are included.

| Scenario | What the model demonstrates |
|---|---|
| Rebalance stock | Move 48 units to Norte, protect Centro's 72-unit reserve, then propose a 24-unit purchase rather than 72. |
| Buy in case packs | A 49-unit gap requires 60 units in packs of 12. Flag the 11 units above the target. |
| Unmet demand | 35 sales and 21 distinct unserved requests in seven days change the estimate from 5 to 8 units per day. A purchase rises from 48 to 84. |

The DC prioritizes stockouts and low coverage without sending below its own reserve or above a branch's target. The trip comparison delivers the **same 365 units** to all five branches: **ARS 361,744.43** for five direct trips versus **ARS 279,430.13** for two consolidated trips. Feasibility checks cover weight, freight volume, receiving windows, hours and vehicle non-overlap. Savings are modeled, not observed.

**Trip costing:** wage and crew burden, overtime premium, working hours including loading, unloading and waiting; kilometers including return, loaded/empty diesel, tolls, tires and maintenance; insurance, vehicle taxes, garage, depreciation and administration. The fictional October base is multiplied **once** by 1.0251, the November 2026 FADEEAC general adjustment. [Original FADEEAC table hosted by ATC Rosario](https://atc-rosario.com.ar/wp-content/uploads/2021/02/30-11-NOVIEMBRE-2026.pdf). It is an index, not a carrier tariff. Illustrative price before taxes separates a 5% contingency and 15% margin on revenue.

Run `python src/run.py`, then `python src/test_model.py` (Python 3.10+, no additional dependencies). Inputs are under `data/` and checks under `evidence/`. Read the [full Spanish methodology](README.md) for definitions, daily projection and limitations.

## Truck outage

The contingency model compares an in-house van, inter-branch transfer and a hired truck against the **same 256 units promised today**. It computes an illustrative **ARS 345,185.55 external freight ceiling** from the best non-external plan, logistics cost and expected cancellation margin. See the [detailed assumptions and dispatch order](docs/contingencia.md).
