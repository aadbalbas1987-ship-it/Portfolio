# 02 · On-time deliveries

[Español](README.md) · **English**

[Download Power BI project](power-bi.zip) · [Executive view](tablero.en.png) · [Spanish graphic](tablero.png) · [Case presentation (English PDF)](caso.en.pdf)

**Decision:** Decide which supplier needs follow-up and which overdue purchase lines to escalate.

**In the report:** Compare the on-time rate for received lines with the broader metric. On **Evidencia** (Evidence), filter for open overdue lines and check each commitment date.

**Unfiltered checks:** **70%** on received lines, **63.64%** when including overdue open lines, and **2** open overdue lines.

Extract the entire ZIP, open the `.pbip` file, and select **Refresh**. The dataset is embedded; no external accounts or connections are required.

## Data and rule

Demonstration with **24 synthetic purchase order lines**, four fictional suppliers, three product families, and a fixed cut-off of October 31, 2026. The grain is a purchase order line, not an order, box, or partial delivery. A line received by the cut-off is on time if the receipt date does not exceed its commitment date. An unreceived line is overdue only if its commitment date is earlier than the cut-off; receipts after the cut-off do not count yet. Delays are calendar days and are measured only for late lines.

## Finding and recommendation

**14 of 20 received lines were on time (70%).** Six late lines averaged 3.7 days late, and two additional lines remained open and overdue. Supplier B was on time for two of five lines (40%) and accounted for three of four late packaging lines; supplier D was on time for all five. I'd review packaging commitments with B first and request confirmed dates for both overdue open items, with owners and separate follow-up.

**Limit.** Five receipts per supplier do not establish ongoing performance. No received quantities or partial receipts are included: this is punctuality, not OTIF. Calendar days do not imply a business-day SLA.

## Reproduce and verify

Run `python reproducir.py` here to load `compras.csv` into SQLite, run `queries.sql`, validate denominators and totals, and regenerate `dashboard.json`. Check: 24 = 14 on time + 6 late + 2 open overdue + 2 open not yet due. Run `python -B -m unittest -v test_caso` for input and reconciliation tests without changing outputs. Enter dates as `YYYY-MM-DD`.

## Rebuild in Power BI

Import the CSV. In Power Query, create `situacion` using the SQL rules and a fixed cut-off of October 31, 2026. Convert both date fields to dates, keeping blanks null. The documented DAX uses the original identifiers:

```dax
Líneas recibidas = CALCULATE(COUNTROWS(Compras), Compras[situacion] IN {"puntual","tardia"})
Líneas puntuales = CALCULATE(COUNTROWS(Compras), Compras[situacion] = "puntual")
Puntualidad % = DIVIDE([Líneas puntuales], [Líneas recibidas])
Pendientes vencidas = CALCULATE(COUNTROWS(Compras), Compras[situacion] = "abierta_vencida")
```

Use cards for punctuality, average delay, and overdue open lines; show received counts by supplier, late lines by family, and a filtered overdue table. Format the rate as a percentage. If your DAX locale requires semicolons, use them instead of commas as argument separators.
