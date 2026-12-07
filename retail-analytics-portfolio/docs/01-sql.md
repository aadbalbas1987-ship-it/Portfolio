# Práctica SQL: tres consultas que tenés que poder explicar

**Español** · [English](01-sql.en.md)

Abrí la base generada con DB Browser for SQLite o `sqlite3 output-demo/retail.sqlite`. Usá primero los archivos de `sql/` como referencia, pero intentá resolver las consignas antes de copiar las respuestas.

1. **Ventas por país.** Sumá `line_total_pence` solo cuando `line_kind = 'sale'`. Agrupá por `country`. Dividí por 100.0 para mostrar libras recién al final. Explicá por qué contar filas no te da la cantidad de pedidos.
2. **Cancelaciones mensuales.** Agrupá por los primeros siete caracteres de `invoice_date` y separá las ventas de las cancelaciones con `CASE`. La tasa por monto es cancelaciones en valor absoluto sobre ventas brutas del mismo mes, no sobre ventas netas. Usá `NULLIF` para el denominador cero.
3. **Cliente y recurrencia.** Excluí los clientes sin ID solo en esta consulta. Contá facturas distintas por cliente con `COUNT(DISTINCT invoice_id)`. Identificá clientes con dos o más facturas clasificadas como venta. No lo llames retención: solo mide recurrencia en la ventana observada.

## Comprobación

Tomá un país y un mes, recalculá el resultado con un filtro directo y comparalo con el resumen. Agregá una breve nota: período, moneda, qué excluiste y por qué. Esa nota vale más para el portfolio que una captura sin contexto.

Si no tenés instalado el comando `sqlite3`, podés ejecutar la primera consulta con el SQLite que ya trae Python:

```bash
python - <<'PYTHON'
import sqlite3
from pathlib import Path

with sqlite3.connect("file:output-demo/retail.sqlite?mode=ro", uri=True) as db:
    rows = db.execute(Path("sql/01_kpis.sql").read_text())
    print([column[0] for column in rows.description])
    print(*rows, sep="\n")
PYTHON
```

Para la segunda consulta, cambiá solo el nombre del archivo a `sql/02_evolution.sql`. Para datos reales, cambiá la carpeta de la base a `output-uci`.
