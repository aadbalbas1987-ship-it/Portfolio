# 05 · Is the dashboard ready at 08:00?

[Español](README.md) · **English**

[Download Power BI project](power-bi.zip) · [Executive view](tablero.en.png) · [Spanish graphic](tablero.png) · [Case presentation (English PDF)](caso.en.pdf)

**Decision:** Measure on-time dashboard delivery even when the pipeline never runs.

**In the report:** Use expected days as the denominator, then filter by week. On **Evidencia** (Evidence), distinguish missing input, late publication, and blocked duplicate resends.

**Unfiltered checks:** **16/20** on-time deliveries, **18/20** publications, and **4** blocked duplicates.

Extract the entire ZIP, open the `.pbip` file, and select **Refresh**. Data is embedded; no external accounts or connections are required.

## From event to metric

Synthetic lab for daily deliveries from September 7 to October 2, 2026, not production monitoring or evidence of savings, working alerts, or deployment. Include **one row per expected date** even if nothing arrives. Use the schedule, not execution count, as the denominator. The scenario validates 20 exact Monday-to-Friday dates (no holidays modeled), including missing deliveries. The fixed cut-off is 08:00; input times are local HH:MM and this example does not span midnight.

| Status | Rule |
|---|---|
| On time | Valid publication at or before 08:00. |
| Late | Valid publication after 08:00. |
| Missing file | No receipt recorded for the expected date; a rejected resend does not count. |
| Not published | A file was received but no valid publication was recorded. |

**Finding.** **16 of 20 (80%)** published on time; **2** were late, **1** file never arrived, and **1** arrived but never published. Seven retries and four blocked duplicates are not new deliveries. The week starting September 14 reached only **60%**.

**Decision.** Separate missing-input alerts from failures after receipt. Incoming-email triggers cannot detect that nothing arrived. Use a scheduled check to compare expected dates with confirmed publications at cut-off. Use one publication per date and version, hash attachments to block exact resends, and keep the last valid output if the new one fails. In testing, simulate a missing file, an invalid attachment, and an exact resend; record expected and observed results.

**Limits.** The CSV has date-level summaries, not technical causes, hashes, or individual attempts. It does not measure repair time or 24/7 availability. Production needs a shared clock, explicit time zone, holiday handling, an event log, and a correction policy.

## Reproduce

```bash
python reproducir.py
python -B -m unittest -v test_caso.py
```

Requires Python 3.9+ and bundled SQLite. The script loads the CSV in memory, runs `queries.sql`, validates four statuses and weekly totals, and generates `dashboard.json`. The `estado_diario` view explains why each date does or does not count.

## Rebuild in Power BI

Import `datos.csv` as **Entregas**. Set the date field to date and three time fields to time, preserving nulls. The documented DAX uses original status values and model names:

```dax
Estado =
SWITCH(
    TRUE(),
    ISBLANK(Entregas[recepcion_local]), "Sin archivo",
    ISBLANK(Entregas[publicacion_local]), "No publicado",
    Entregas[publicacion_local] > Entregas[corte_local], "Tarde",
    "A tiempo"
)

Días esperados = COUNTROWS(Entregas)

Días a tiempo =
CALCULATE(COUNTROWS(Entregas), Entregas[Estado] = "A tiempo")

Puntualidad % = DIVIDE([Días a tiempo], [Días esperados])

Días sin publicación =
CALCULATE(COUNTROWS(Entregas), Entregas[Estado] IN { "Sin archivo", "No publicado" })

Duplicados bloqueados = SUM(Entregas[duplicados_bloqueados])
```

Use cards for punctuality, unpublished days, and blocked duplicates, plus weekly trends and bars for exceptions. Never use run or attempt count as the denominator. The included executive graphic was generated separately from Power BI. If your DAX locale requires semicolons, use them instead of commas as argument separators.
