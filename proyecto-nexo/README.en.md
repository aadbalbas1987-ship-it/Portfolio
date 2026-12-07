# Nexo | Executive Control Center

[Español](README.md) · **English**

**Flagship project by Andrés Díaz · Power BI, Python, and SQL**

The retailer is selling more but has insufficient cash for the coming weeks. Nexo combines sales, collections, procurement, suppliers, inventory, and payments to decide which receivable to collect early, which order to reschedule, and which replenishment to protect.

| Case evidence | Simulation result |
|---|---:|
| Net sales, October → November | ARS 9,947,520 → ARS 17,959,800 (+80.55%) |
| November gross margin | ARS 5,948,800 (33.12%) |
| Cash at November 30, 2026 | ARS 1,200,000 |
| Minimum weekly closing cash over 13 weeks, Base | −ARS 13,989,500 · 5 negative closes |
| Minimum weekly closing cash, Combined | −ARS 8,383,100 · 3 negative closes |
| Improvement in the minimum | ARS 5,606,400 · a shortfall **remains** |

![English summary of the Nexo decision and its supporting documents](vistas/executive-evidence.en.png)

## Explore the demo

[Download the original Spanish interactive demo](Nexo%20-%20Demo%20interactiva.zip) and open the extracted HTML file in your browser. It works offline. Under **Tesorería** (Treasury), select **Combinado** (Combined), then open document **FV-0073** or **OC-0026** in the detail view.

[Executive presentation (English PDF)](Nexo%20-%20Executive%20case.en.pdf) · [Spanish PDF](Nexo%20-%20Caso%20gerencial.pdf) · [Treasury view (Spanish)](vistas/03-tesoreria.jpg) · [Reconciliation results](datos/conciliacion.json)

The English graphic summarizes the synthetic case; the original Treasury image comes from the web demo. Neither is a Power BI Desktop screenshot. The separate editable Power BI edition was prepared but is not published until both Refresh and the figures are verified in Desktop.

## Decisions

- **Bring forward FV-0073.** Move collection of ARS 3,128,400 to December 3, subject to customer confirmation.
- **Defer OC-0026.** Move a planned ARS 2,478,000 commitment from December 4 to December 22. SKU NX07 at the Central branch has seven units on hand against a minimum of five, with three sold in November. That makes it a candidate for deferral, not a guarantee of availability.
- **Protect OC-0025.** NX01 is already out of stock in the North branch. Keep the replenishment rather than using a critical item to bridge a cash shortfall.
- **Next decision:** The combined case still bottoms out at −ARS 8.38 million. The business needs a second liquidity plan (additional confirmed receipts, negotiated due dates, or financing); none is assumed approved.

## What supports the result

- **The editable Power BI model was designed with 18 tables, 27 relationships, and 49 DAX measures.** Branch, product, and calendar dimensions are shared where appropriate. The cash flow uses a separate 13-week date dimension. One sales row is one single-line invoice in this demo. Fact tables are not joined to sum amounts.
- **Document traceability.** Sales and collections reconcile on `Factura`; purchases and payments on `Orden`; receipts and issues post to the inventory ledger. An open order is a planned cash flow, not an accounts payable balance. The alternatives change timing without changing amounts or final cash.
- **18 SQLite reconciliation checks** cover duplicates, integrity, net sales, collections and payments through cut-off, document balances, stock quantities and valuations, obligations versus plans, opening balance, and scenario consistency. This is not an external audit.
- **Scope:** All figures are nominal ARS excluding VAT, and all data is synthetic. The model is a deterministic operating forecast, not a probability model; it does not project new sales or include unmodeled debt service and taxes. Operating amounts are simulated by branch. Cash is opening balance plus movements. Risk is measured on weekly closes, not daily lows.

## Reproduce

From the project folder, using Python 3.10+ without additional packages:

```bash
python src/generar.py
python src/web.py
```

`datos/conciliacion.json` records the scenario results and each test outcome. The CSVs are the auditable source. Workplace data, emails, users, credentials, and local configuration are not published.

### Model at a glance

```mermaid
flowchart LR
    subgraph Operations
      A[Sales invoices] --> B[Applied collections]
      C[Received orders] --> D[Applied payments]
      A --> E[Stock issues]
      C --> F[Receipts]
      E --> G[Inventory ledger]
      F --> G
    end
    A --> H[Reconciled balances]
    B --> H
    C --> H
    D --> H
    H --> I[Projected cash: 13 weeks]
    J[Open purchase orders] --> I
    K[Cash at cut-off] --> I
    G --> L[Inventory by SKU and branch]
    I --> M[Executive Control Center]
    L --> M
```
