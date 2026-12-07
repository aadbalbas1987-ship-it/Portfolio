# 01 · Ventas con contexto

**Pregunta de negocio.** ¿Qué mercado fuera del Reino Unido lideró en ventas netas en noviembre y cómo se compara con la evolución mensual?

**Origen y granularidad.** [UCI Online Retail](https://doi.org/10.24432/C5BW33) (D. Chen, CC BY 4.0). Una línea de factura; GBP. La vista combina ventas y cancelaciones conservando su signo, pero excluye ajustes y registros sin cargo del neto. Las repeticiones exactas se señalan; no se eliminan automáticamente.

**Hallazgo verificado.** Francia lideró fuera del Reino Unido en noviembre de 2011 con GBP 30.697,51 netas, seguida de Irlanda con GBP 30.413,05. La diferencia de GBP 284,46 es estrecha: no basta para justificar una expansión. Evaluaría varios meses y el costo de distribución antes de invertir.

**Control.** Se reejecutó el flujo original sobre 541.909 líneas y se comprobó que bruto menos magnitud de cancelaciones es igual al neto. Diciembre termina el día 9 y se excluye de la comparación de meses completos. No hay costos ni margen en la fuente.

**Reproducir.** Generá `retail.sqlite` siguiendo el [proyecto base](../../retail-analytics-portfolio/README.md). Corré desde esta carpeta `python reproducir.py /ruta/a/retail.sqlite`. `queries.sql` contiene las tres consultas. El tablero PNG se genera desde los resultados JSON con el renderizador del índice.

**Power BI.** Importá el CSV del proyecto base, vinculá el calendario a la fecha de factura, usá medidas separadas de venta bruta y cancelaciones y comprobá el mismo país y mes contra SQL. El PNG es una visualización generada, no una captura ni un archivo PBIX.
