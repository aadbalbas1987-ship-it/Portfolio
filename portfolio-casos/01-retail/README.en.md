# 01 · Sales in context

[Español](README.md) · **English**

[Download Power BI project](power-bi.zip) · [Executive view](tablero.en.png) · [Spanish graphic](tablero.png) · [Case presentation (English PDF)](caso.en.pdf)

**Decision:** Compare markets without mixing sales and returns.

**In the report:** Filter on **November 2011** and check the ranking outside the UK. On **Evidencia** (Evidence), confirm that gross sales less cancellations equals net sales and review the flagged duplicates.

**Unfiltered checks:** **GBP 9,758,809.99** in total net sales; **GBP 30,697.51** for France in November. December 2011 is a partial month.

Extract the entire ZIP, open the `.pbip` file, and select **Refresh**. Data is embedded; no external accounts or connections are required.

**Business question.** Which non-UK market led net sales in November, and how does that compare with the monthly trend?

**Source and grain.** [UCI Online Retail](https://doi.org/10.24432/C5BW33), D. Chen, CC BY 4.0. One invoice line in GBP. The calculation retains the signs of sales and cancellations; adjustments and zero-charge entries are excluded. Exact repeat rows are flagged, not automatically removed.

**Verified finding.** France led non-UK markets in November 2011 (GBP 30,697.51), ahead of Ireland (GBP 30,413.05). The GBP 284.46 difference is too narrow to justify expansion on its own. I'd check several months and distribution costs before investing.

**Check.** Re-running the pipeline on 541,909 rows confirmed that gross sales minus the magnitude of cancellations equals net sales. December stops on the 9th and is excluded when comparing complete months. The source provides no cost or margin data.

**Reproduce.** Generate `retail.sqlite` with the [foundation project](../../retail-analytics-portfolio/README.en.md). From this directory, run `python reproducir.py /path/to/retail.sqlite`. `queries.sql` contains three queries; the index renderer uses the JSON results to create the PNG.

**Power BI model.** The portable version uses aggregates by month and market group. The Python/SQLite foundation retains the public source detail for recalculation and cross-checks. Do not sum distinct invoices across groups.
