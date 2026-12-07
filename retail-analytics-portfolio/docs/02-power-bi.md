# Power BI: tablero de ventas y cancelaciones

**Español** · [English](02-power-bi.en.md)

Desde Power BI Desktop, en Windows, importá `sales_lines.csv` generado por Python. Nombrá la tabla `Ventas`. Configurá `invoice_id`, `stock_code` y `customer_id` como **Texto**, `line_total_pence` como **Número entero** e `invoice_date` como **Fecha/hora**, verificando la vista previa. Creá en Power Query una columna de tipo fecha llamada `Fecha`, sin hora. Construí una dimensión calendario continua y vinculá `Calendario[Fecha]` (1) con `Ventas[Fecha]` (*) usando filtro en una dirección.

Creá estas medidas (si tu configuración usa punto y coma, ajustá los separadores):

```dax
Ventas brutas GBP =
DIVIDE(CALCULATE(SUM(Ventas[line_total_pence]), Ventas[line_kind] = "sale"), 100)

Cancelaciones GBP =
-DIVIDE(CALCULATE(SUM(Ventas[line_total_pence]), Ventas[line_kind] = "cancellation"), 100)

Ventas netas GBP =
[Ventas brutas GBP] - [Cancelaciones GBP]

Tasa cancelación por importe =
DIVIDE([Cancelaciones GBP], [Ventas brutas GBP])

Facturas de venta =
CALCULATE(DISTINCTCOUNT(Ventas[invoice_id]), Ventas[line_kind] = "sale")
```

**Una página alcanza:** tarjetas de ventas netas, tasa por importe y facturas; gráfico mensual de ventas brutas y cancelaciones; barras por país y filtro de período. Mostrá GBP y marcá diciembre de 2011 como incompleto. Para la revisión, elegí un país y un mes y verificá que las medidas coincidan con SQLite usando las mismas reglas.

Para abrir el informe portable con sus dos páginas y datos incorporados, usá el [proyecto del caso de Ventas](../../portfolio-casos/01-retail/power-bi.zip). Este documento conserva la receta para reconstruir el análisis desde la base detallada.
