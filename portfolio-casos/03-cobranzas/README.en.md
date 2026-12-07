# 03 · Collections priorities

[Español](README.md) · **English**

[Download Power BI project](power-bi.zip) · [Executive view](tablero.en.png) · [Spanish graphic](tablero.png) · [Case presentation (English PDF)](caso.en.pdf)

**Decision:** Prioritize collections by age and balance, not just invoice count.

**In the report:** Filter a portfolio and compare the full overdue amount with the 61+ day bucket. On **Evidencia** (Evidence), verify the invoice concentrating the balance and the weighted days overdue.

**Unfiltered checks:** **ARS 1,685,000** open; **ARS 1,160,000** overdue; **ARS 475,000** more than 60 days overdue.

Extract the entire ZIP, open the `.pbip` file, and select **Refresh**. Data is embedded; no external accounts or connections are required.

## Data and rule

Demonstration with **18 synthetic invoices** and four fictional collections portfolios, in nominal Argentine pesos at the October 31, 2026 cut-off. One invoice per row. Collections are known cumulative receipts through the cut-off, not individual payments. Open balance equals invoiced amount less collected amount. A positive open balance is overdue only if its due date is earlier than the cut-off; items due on the cut-off remain current. Age buckets are current, 1–30, 31–60, and 61+ calendar days.

## Finding and recommendation

**ARS 1,685,000** is open across **16 invoices**; **ARS 1,160,000 (68.8%)** is overdue. Three invoices total ARS 475,000 in the 61+ bucket; portfolio A accounts for ARS 250,000 (52.6% of that bucket). I'd check payment posting and possible disputes for that invoice before assigning dated follow-up on the other 61+ items. This is a prioritization tool, not an estimate of recoverable cash.

**Limit.** One snapshot does not establish a trend. There are no payment events, disputes, credit notes, or historical behaviors. Do not promise recovery or reconstruct previous dates using today's cumulative receipts.

## Reproduce and verify

Run `python reproducir.py` here. The script loads `cartera.csv` into SQLite, runs `queries.sql`, verifies balances and buckets, and regenerates `dashboard.json`. Reconcile ARS 2,015,000 invoiced − ARS 330,000 collected = ARS 1,685,000 open. The overdue total reconciles to ARS 410,000 + ARS 275,000 + ARS 475,000. Run `python -B -m unittest -v test_caso` without changing outputs. Input dates use `YYYY-MM-DD`.

## Rebuild in Power BI

Import the CSV, exclude invoices issued after the cut-off, and derive `dias_mora` and `tramo` in Power Query using the SQL rules. Set October 31, 2026 as a fixed parameter, not TODAY. The original DAX uses these identifiers:

```dax
Saldo = SUM(Cartera[importe_ars]) - SUM(Cartera[cobrado_al_corte_ars])
Saldo vencido = CALCULATE([Saldo], Cartera[dias_mora] > 0)
Tasa de mora = DIVIDE([Saldo vencido], [Saldo])
Mora 61+ = CALCULATE([Saldo], Cartera[dias_mora] > 60)
```

Use cards for total balance, overdue balance, and the 61+ bucket; plot age and concentration by portfolio. Sort age by its index, not its label. Drill through to fictional invoices with positive balances only. If your DAX locale requires semicolons, use them instead of commas as argument separators.
