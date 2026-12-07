# Si el camión no sale

El camión **CAM-02** se avería 1 h 30 min después de iniciar la jornada. Queda el utilitario y se puede contratar un vehículo externo desde la hora 1,95 (horas transcurridas, no hora de reloj). Una tercera opción protege Norte con un traslado desde Centro, manteniendo 72 unidades en la sucursal donante. Son planes alternativos para **las mismas 256 unidades prometidas para hoy**, no tres lotes que deban enviarse juntos.

| Opción | Unidades prometidas entregadas a tiempo | Costo interno | Margen en riesgo, antes de hipótesis | Pérdida esperada al 65% |
|---|---:|---:|---:|---:|
| Utilitario solo | 187/256 | 164.901,74 | 384.900 | 250.185 |
| Traslado lateral + utilitario | 135/256 | 164.224,50 | 723.300 | 470.145 |
| Flete externo + utilitario | 256/256 | 69.901,19 + cotización | 0 | 0 |

Las 365 unidades de mercadería total incluyen reabastecimiento no prometido al cliente ese día. No se usa ese total para inflar el nivel de servicio. Los márgenes unitarios por SKU y el 65% de cancelación de pedidos no atendidos son **supuestos ficticios**, no tasas medidas.

- **Costo para comparar** = costo logístico (interno + flete cuando corresponda) + pérdida esperada de margen por unidades prometidas que no llegan. No se toma toda la venta como pérdida.
- **Límite del flete** = mejor costo esperado sin flete − costo esperado del plan con flete, antes de la cotización. El techo del caso es **ARS 345.185,55**. Por encima cuesta más en este criterio; si hay una obligación de servicio externa al ejercicio, se evalúa aparte.
- La empresa no paga un segundo costo interno por el camión averiado en el plan contratado. Comparamos costo imputado en las rutas más margen esperado; reparación del camión, penalidades, costos hundidos comunes y compra de emergencia no se modelan.
- Abrí `data/contingencia_orden_salida.csv` por plan para ver origen, destino, SKU, cantidad, salida y llegada; el segundo CSV detalla unidades que no llegan y margen bruto en riesgo. Todo auditable en `data/contingencia.json` y `src/contingency.py`.
