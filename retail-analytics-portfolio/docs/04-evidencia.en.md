# Run evidence

[Español](04-evidencia.md) · **English**

## Included synthetic sample

| Check | Result |
|---|---:|
| Lines received | 8 |
| Lines accepted | 7 |
| Lines set aside | 1 |
| Exact repeat rows flagged | 1 |
| Lines without customer ID | 2 |
| Gross sales | GBP 13.01 |
| Cancellations (magnitude) | GBP 2.50 |
| Net sales | GBP 10.51 |
| Adjustments, separate | GBP −1.50 |

Counts reconcile: 8 = 7 + 1. Commercial totals also reconcile: GBP 13.01 − GBP 2.50 = GBP 10.51. The sample demonstrates unusual inputs, not trends.

**Acceptance tests:** CSV and XLSX inputs, sterling amounts, invalid headers, rejection threshold, preserving previous outputs, SQL execution, and generated SQLite integrity.

## Public data: UCI Online Retail

Reproduced run with the official XLSX (SHA-256: `43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d`).

- **541,909 lines processed** with no format rejections; **135,080** lack a customer ID, and **5,268** exact repeat rows were flagged rather than removed. No rejections does not make every row suitable for every analysis.
- **GBP 9,758,809.99** in commercial net sales: GBP 10,655,622.48 of classified sales less GBP 896,812.49 of cancellation magnitude, retaining flagged repeats and excluding adjustments.
- The UK accounts for **84.60%** of gross sales. November 2011 was the strongest complete month at **GBP 1,461,756.25** net. December covers only nine days; the change from November does not demonstrate a drop in demand.

Reproduce with `sql/01_kpis.sql`, `sql/02_evolution.sql`, `sql/03_markets.sql`, and `quality.json`.
