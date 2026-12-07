# 04 · Stock inmovilizado y riesgo de quiebre

**Español** · [English](README.en.md)

[Descargar proyecto de Power BI](power-bi.zip) · [Vista ejecutiva](tablero.png) · [Presentación del caso](caso.pdf)

**La decisión:** Separar lo urgente para reponer de lo que conviene dejar de comprar.

**En el reporte:** Filtrá por categoría y por prioridad. En **Evidencia**, conciliá físico, reservado y disponible antes de interpretar la cobertura; separá los artículos sin ventas observadas.

**Control sin filtros:** **5 SKU en riesgo**, incluidos **2 quiebres**; **ARS 221.000** disponibles sin ventas observadas en 28 días.

Para abrir el proyecto, extraé el ZIP completo, abrí el archivo `.pbip` y elegí **Actualizar**. Los datos del caso están incorporados y no requieren cuentas ni conexiones externas.

**Pregunta:** ¿qué productos requieren atención inmediata y en cuáles conviene frenar la reposición?

Caso de inventario y planeamiento con **datos sintéticos**. Corte: 30/09/2026. No representa operaciones de una empresa real.

## Del dato a la decisión

| Elemento | Definición |
|---|---|
| Granularidad | Una fila por SKU en un único corte; doce SKU, cinco categorías. |
| Stock disponible | Stock físico menos unidades reservadas. |
| Cobertura | Disponible × 28 / unidades vendidas en los últimos 28 días. Si no hubo ventas, no se calcula. |
| Riesgo | SKU con ventas observadas y sin stock disponible (quiebre), o con menos de 7 días de cobertura. |
| Capital sin demanda observada | Unidades disponibles × costo unitario de SKU sin ventas en esa ventana. Es valor a costo, no pérdida. |

**Hallazgo calculado.** Cinco SKU están en riesgo. Dos ya están en quiebre: **A01** y **C01** tienen inventario físico, pero todo está reservado. En el otro extremo, tres SKU sin ventas observadas concentran **ARS 221.000** de capital disponible; Hogar explica **ARS 108.000**.

**Decisión.** Revisar hoy cómo atender A01 y C01 sin ignorar las reservas vigentes. Para cobertura baja, priorizar según ventas y confirmar próximas entregas. Antes de reponer el SKU E01, verificar si las cero ventas se deben a estacionalidad, problemas de publicación o falta de demanda. No aplicar un descuento automático.

**Contrato de datos.** Para cada SKU, stock físico, reservas y ventas están expresados en su misma unidad base; el costo es por unidad base y en ARS enteros. No se convierten cajas a unidades ni se mezclan monedas. Los datos negativos, fraccionarios, SKU repetidos y reservas mayores que el stock físico se rechazan en este modelo de reservas físicas; las órdenes pendientes se modelarían aparte.

**Límites.** Los 7 días son un umbral ilustrativo, no un stock de seguridad. No hay tiempos de proveedor, órdenes en tránsito, devoluciones ni historia de faltantes; ventas observadas no equivalen a demanda no atendida. Para una revisión real agregaría tránsito y plazo por SKU.

## Cómo reproducir

```bash
python reproducir.py
python -B -m unittest -v test_caso.py
```

Solo Python 3 y su SQLite integrado. El programa carga `datos.csv` en memoria, ejecuta `queries.sql`, reconcilia las categorías con los totales y actualiza `dashboard.json`. La vista `diagnostico` permite seguir cada indicador hasta el SKU.

## Cómo llevarlo a Power BI

Importar `datos.csv` como **Inventario**. Crear estas columnas calculadas; marcar costo como moneda ARS. Si el editor DAX está configurado en español, puede pedir `;` en lugar de `,`.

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

Las tres primeras son columnas; las restantes, medidas. Sumar tarjetas de SKU en riesgo, SKU en quiebre y capital sin demanda; usar barras por categoría y una tabla de excepciones por SKU. Confirmar los tres resultados contra SQL antes de publicar. La vista incluida se genera fuera de Power BI; estas instrucciones permiten recrearla allí.
