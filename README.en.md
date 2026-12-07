# Andrés Díaz | Data Analytics Portfolio

[Español](README.md) · **English**

**Finance · SQL · Python · BI**

I start with a business question and finish by validating the data behind the answer. This repository brings together five reproducible cases and a presentation of how I work. The sales case uses public data; the others use fictional data and do not report real company results.

## From email to dashboard

**[Ingestion and data quality lab](proyecto-correo-a-tablero/README.en.md)**: 15 controls, atomic publication and duplicate-safe resends. Fictional data, reproducible evidence and a browser demo show why an invalid file cannot replace the last valid batch.

## Flagship project

**[Nexo · Executive Control Center](proyecto-nexo/README.en.md)** brings together sales, procurement, inventory, collections, and payments. It simulates a business with rising sales but a projected cash shortfall, showing which decisions change the timing and which source documents explain the numbers.

[Interactive demo (Spanish)](proyecto-nexo/Nexo%20-%20Demo%20interactiva.zip) · [Executive presentation (English PDF)](proyecto-nexo/Nexo%20-%20Executive%20case.en.pdf)

## What you can explore

| Case | Decision |
| --- | --- |
| [01 · Sales in context](portfolio-casos/01-retail/README.en.md) | Compare net sales and cancellations without treating partial months as complete. |
| [02 · On-time deliveries](portfolio-casos/02-compras/README.en.md) | Separate late deliveries from open purchases already past due. |
| [03 · Collections priorities](portfolio-casos/03-cobranzas/README.en.md) | Identify overdue balances and concentration by receivables portfolio. |
| [04 · Inventory](portfolio-casos/04-inventario/README.en.md) | Distinguish stockout risk from capital tied up in items with no observed sales. |
| [05 · Data quality](portfolio-casos/05-calidad/README.en.md) | Measure on-time dashboard delivery, even on days when the pipeline never ran. |
| [06 · Before publishing the number](portfolio-casos/06-presentacion/README.en.md) | See my working method through a fictional reconciliation. |

[Dashboard and PDF index](portfolio-casos/README.en.md) · [Retail Analytics foundation project](retail-analytics-portfolio/README.en.md) · [Power BI review guide](GUIA%20DE%20REVISION%20BI.en.md) · [Release review](REVISION.en.md)

Each of the five analytical cases includes an **editable Power BI project**, an executive view, and an evidence page. The index brings together the downloads, data sources, and metric checks. This edition does not contain credentials, workplace files, or history from other repositories. Original assets are labeled when available only in Spanish.

## Local verification

Install the [foundation project](retail-analytics-portfolio/README.en.md) dependencies and run `python verificar.py` from the repository root. This checks links, tests, and lab outputs. Pass `--retail-db PATH_TO_RETAIL.SQLITE` to recalculate the sales case. Use `--render` with Pillow, ReportLab, and the required fonts to regenerate the PDFs and dashboard graphics. The lab tests do not connect to Odoo, IMAP, or any external account.

## Distribution and replenishment

**[Brújula Hogar](proyecto-logistica-stock/README.en.md)**. Five fictional branches and a DC: inventory decisions, case-pack purchasing and two delivery plans with transparent labor, cost and rate breakdowns.
