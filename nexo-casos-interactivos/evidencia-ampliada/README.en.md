# Nexo Avance · Expanded evidence

[Español](README.md)

Six **entirely fictional** datasets for Andrés Antolín Díaz Balbás’s demonstrations. No real company, customer, or supplier records are included. Figures in ARS; UTF-8 CSV files. The website applies cutoff filters and simulations; these files retain the full inputs.

| Case | Granularity and rules |
| --- | --- |
| [Sales](data/ventas.csv) | One row per day and active channel. October is complete; November ends on day 20. Compare through the same day in both months. Net = gross − cancellations. |
| [Purchasing](data/compras.csv) | One order line. 0 means a complete receipt is not recorded; partial receipts are out of scope. |
| [Collections](data/cobranzas.csv) | One invoice as of November 30, 2026. Days overdue are never negative. |
| [Inventory](data/inventario.csv) | One SKU per ID. Available = on hand − reserved. Coverage is undefined with no observed sales. |
| [Data delivery](data/entrega.csv) | One file; times are minutes from midnight. −1 means a stage was not observed. On-time status uses validation time. |
| [Reconciliation](data/conciliacion.csv) | One batch from the November close. Reason codes represent assumptions in this fictional scenario, not general diagnoses. |
