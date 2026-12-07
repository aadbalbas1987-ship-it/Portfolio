# 03 · Prioridad de cobro

**Español** · [English](README.en.md)

[Descargar proyecto de Power BI](power-bi.zip) · [Vista ejecutiva](tablero.png) · [Presentación del caso](caso.pdf)

**La decisión:** Priorizar cobranzas según antigüedad y saldo, no solo por cantidad de facturas.

**En el reporte:** Filtrá una cartera y compará el monto vencido con el tramo 61+. En **Evidencia**, verificá la factura que concentra el saldo y los días de mora ponderados.

**Control sin filtros:** **ARS 1.685.000** abiertos; **ARS 1.160.000** vencidos; **ARS 475.000** en 61+ días.

Para abrir el proyecto, extraé el ZIP completo, abrí el archivo `.pbip` y elegí **Actualizar**. Los datos del caso están incorporados y no requieren cuentas ni conexiones externas.

**Pregunta.** ¿Cuánto saldo está vencido y en qué cartera conviene empezar a gestionar la mora más antigua sin perder de vista el total abierto?

## El dato y su regla

Caso demostrativo con **18 facturas sintéticas**, cuatro carteras ficticias y saldos en pesos argentinos nominales al 31/10/2026. Cada fila representa una factura; el cobro es el acumulado conocido hasta el corte, no un pago individual. El saldo es monto facturado menos cobrado. Se considera vencida una factura con saldo positivo y vencimiento anterior al corte: la que vence el mismo día se muestra al día. Los tramos son al día, 1–30, 31–60 y 61+ días calendario.

## Del tablero a una decisión

**ARS 1.685.000 abiertos en 16 facturas**; de esos, **ARS 1.160.000 están vencidos (68,8 %)**. El tramo de 61+ días suma ARS 475.000 en tres facturas y la cartera A concentra ARS 250.000 (52,6 % del tramo). Empezaría por verificar aplicación de pagos y eventuales reclamos de esa factura; luego asignaría una gestión con fecha al resto del 61+. El tablero sirve para priorizar, no para inferir un monto recuperable.

**Límite.** Una sola foto del corte no muestra tendencia. No hay eventos de pago, disputas, notas de crédito ni comportamiento histórico. No usar el indicador para prometer cobros ni reconstruir días previos con el acumulado actual.

## Reproducir y verificar

Desde esta carpeta: `python reproducir.py`. Carga `cartera.csv` en SQLite, ejecuta `queries.sql`, verifica saldos y tramos y regenerará `dashboard.json`. Cuadre: ARS 2.015.000 facturados − ARS 330.000 cobrados = ARS 1.685.000 abiertos. El vencido cuadra por tramo: ARS 410.000 + ARS 275.000 + ARS 475.000.

Para verificar límites de entrada y el cuadre con el tablero sin modificar los archivos: `python -B -m unittest -v test_caso`. Las fechas de entrada deben usar `AAAA-MM-DD`.

## Cómo llevarlo a Power BI

Importá el CSV, filtrá fechas de emisión posteriores al corte y creá `dias_mora` y `tramo` en Power Query con las reglas SQL. Usá un parámetro fijo de 31/10/2026, no TODAY. En una tabla `Cartera`, podés agregar:

```dax
Saldo = SUM(Cartera[importe_ars]) - SUM(Cartera[cobrado_al_corte_ars])
Saldo vencido = CALCULATE([Saldo], Cartera[dias_mora] > 0)
Tasa de mora = DIVIDE([Saldo vencido], [Saldo])
Mora 61+ = CALCULATE([Saldo], Cartera[dias_mora] > 60)
```

Mostrá tarjetas de saldo, mora y tramo 61+; barras por edad y concentración por cartera. Ordená la edad por su índice, no por el texto. El drill-through puede listar solo facturas ficticias con saldo positivo; no lleva nombres reales. Si la instalación lo requiere, reemplazá las comas de argumentos DAX por punto y coma.
