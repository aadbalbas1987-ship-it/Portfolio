# 02 · Entregas a tiempo

**Español** · [English](README.en.md)

[Descargar proyecto de Power BI](power-bi.zip) · [Vista ejecutiva](tablero.png) · [Presentación del caso](caso.pdf)

**La decisión:** Decidir qué proveedor requiere seguimiento y qué compra vencida escalar.

**En el reporte:** Contrastá el porcentaje sobre líneas recibidas con el indicador ampliado. En **Evidencia**, filtrá pendientes vencidas y revisá la fecha comprometida de cada línea.

**Control sin filtros:** **70 %** sobre líneas recibidas, **63,64 %** incluyendo pendientes vencidas y **2** líneas abiertas vencidas.

Para abrir el proyecto, extraé el ZIP completo, abrí el archivo `.pbip` y elegí **Actualizar**. Los datos del caso están incorporados y no requieren cuentas ni conexiones externas.

**Pregunta.** ¿Qué proveedor necesita atención por sus demoras y a cuál hay que pedir una fecha nueva por un pendiente vencido? Son dos decisiones diferentes: la primera mira entregas anteriores; la segunda, pedidos abiertos.

## El dato y su regla

Caso demostrativo con **24 líneas sintéticas de órdenes de compra**, cuatro proveedores ficticios, tres familias y corte fijo al 31/10/2026. La unidad de análisis es una línea de orden; no una orden, caja o entrega parcial. Una línea recibida hasta el corte es puntual si la fecha real no supera su compromiso. Una línea no recibida al corte está vencida solo si el compromiso es anterior a ese día. Una recepción posterior al corte no se cuenta todavía. La demora se mide en días calendario y solo para las líneas tardías.

## Del tablero a una decisión

**14 de 20 líneas recibidas llegaron a tiempo (70 %).** Las 6 tardías se demoraron 3,7 días en promedio; por separado quedan 2 líneas abiertas vencidas. El proveedor B hizo 2 de 5 entregas puntuales (40 %) y concentra 3 de las 4 tardanzas de embalajes; el proveedor D logró 5 de 5. Revisaría primero los compromisos de embalajes con B y pediría fecha confirmada para ambos pendientes vencidos, con responsables y seguimiento separado.

**Límite.** Cinco recepciones por proveedor describen esta muestra, no un comportamiento permanente. No hay cantidades recibidas ni recepciones parciales: esto es puntualidad, no OTIF. No generalizar los días calendario a un SLA hábil sin agregar un calendario laboral.

## Reproducir y verificar

Desde esta carpeta: `python reproducir.py`. Carga `compras.csv` en SQLite, ejecuta `queries.sql`, prueba denominadores y sumas y regenerará `dashboard.json`. Cuadre para revisar a mano: 24 = 14 puntuales + 6 tardías + 2 abiertas vencidas + 2 abiertas no vencidas.

Para verificar límites de entrada y el cuadre con el tablero sin modificar los archivos: `python -B -m unittest -v test_caso`. Las fechas de entrada deben usar `AAAA-MM-DD`.

## Cómo llevarlo a Power BI

Importá el CSV y prepará en Power Query la columna `situacion` con las reglas de `queries.sql`, usando un parámetro de corte fijado al 31/10/2026. Convertí las dos fechas a tipo fecha, manteniendo los vacíos como nulos. Con una tabla `Compras`, comprobá estas medidas:

```dax
Líneas recibidas = CALCULATE(COUNTROWS(Compras), Compras[situacion] IN {"puntual","tardia"})
Líneas puntuales = CALCULATE(COUNTROWS(Compras), Compras[situacion] = "puntual")
Puntualidad % = DIVIDE([Líneas puntuales], [Líneas recibidas])
Pendientes vencidas = CALCULATE(COUNTROWS(Compras), Compras[situacion] = "abierta_vencida")
```

Mostrá tarjetas de puntualidad, demora y pendientes; barras por proveedor con n recibido, barras de tardanzas por familia y una tabla filtrada de pendientes vencidas. Formateá la tasa como porcentaje. Si tu instalación lo requiere, reemplazá las comas de argumentos DAX por punto y coma.
