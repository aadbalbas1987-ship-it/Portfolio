# 04 · Capital tied up in stock and stockout risk

[Español](README.md) · **English**

[Download Power BI project](power-bi.zip) · [Executive view](tablero.en.png) · [Spanish graphic](tablero.png) · [Case presentation (English PDF)](caso.en.pdf)

**Decision:** Separate urgent replenishment from items that should not yet be reordered.

**In the report:** Filter by category and priority. On **Evidencia** (Evidence), reconcile physical, reserved, and available stock before interpreting coverage. Separate items with no observed sales.

**Unfiltered checks:** **5 at-risk SKUs**, including **2 stockouts**; **ARS 221,000** of available stock with no sales observed over 28 days.

Extract the entire ZIP, open the `.pbip` file, and select **Refresh**. Data is embedded; no external accounts or connections are required.

## Data and decision rules

Synthetic inventory planning case at September 30, 2026; no real company operations.

| Item | Definition |
|---|---|
| Grain | One row per SKU at a single cut-off; 12 SKUs, five categories. |
| Available stock | Physical stock minus reserved units. |
| Days of coverage | Available stock × 28 / units sold in the past 28 days. Undefined when no sales occurred. |
| Risk | SKU with observed sales and zero available stock (stockout), or under seven days of coverage. |
| Capital with no observed demand | Available units × unit cost for SKUs with no sales in the window. This is value at cost, not a loss. |

**Finding.** Five SKUs are at risk. **A01** and **C01** already have stockouts despite physical stock, because it is fully reserved. Three SKUs with no observed sales account for **ARS 221,000** in available capital; the Home category accounts for **ARS 108,000**.

**Decision.** Address A01 and C01 immediately without ignoring reservations. Prioritize low coverage by sales and confirm inbound receipts. Before reordering E01, check whether zero sales reflect seasonality, listing issues, or weak demand. Don't apply an automatic discount.

**Data contract.** Physical stock, reservations, and sales use each SKU's base unit; unit cost is whole ARS per base unit. There are no carton conversions or mixed currencies. Reject negative or fractional input, duplicate SKUs, and reservations above physical stock; model backorders separately.

**Limits.** Seven days is an illustrative threshold, not safety stock. There are no supplier lead times, goods in transit, returns, or stockout history. Observed sales do not capture unmet demand. Add pipeline stock and lead times in a real deployment.

## Reproduce

```bash
python reproducir.py
python -B -m unittest -v test_caso.py
```

Requires Python 3 and its bundled SQLite. The script loads `datos.csv` in memory, runs `queries.sql`, reconciles categories to totals, and refreshes `dashboard.json`. The `diagnostico` view traces metrics back to the SKU.

## Rebuild in Power BI

Import `datos.csv` as **Inventario** and format cost as ARS. The documented DAX uses the original model identifiers:

```dax
Disponible = Inventario[stock_fisico] - Inventario[reservado]

Días cobertura = DIVIDE(28 * Inventario[Disponible], Inventario[unidades_28d])

En riesgo = Inventario[unidades_28d] > 0 && Inventario[Días cobertura] < 7

SKU en riesgo =
CALCULATE(COUNTROWS(Inventario), Inventario[En riesgo] = TRUE())

SKU en quiebre =
CALCULATE(COUNTROWS(Inventario), Inventario[unidades_28d] > 0, Inventario[Disponible] = 0)

Capital sin demanda ARS =
SUMX(
    FILTER(Inventario, Inventario[unidades_28d] = 0),
    Inventario[Disponible] * Inventario[costo_ars]
)
```

The first three expressions are calculated columns; the others are measures. Use cards for risk, stockouts, and capital tied up; chart categories and include a SKU exceptions table. Reconcile the three headline results with SQL before publishing. The included executive image was generated separately from Power BI. If your DAX locale requires semicolons, use them instead of commas as argument separators.
