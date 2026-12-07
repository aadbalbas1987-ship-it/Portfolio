# 05 · ¿Está el tablero listo a las 08:00?

**Español** · [English](README.en.md)

[Descargar proyecto de Power BI](power-bi.zip) · [Vista ejecutiva](tablero.png) · [Presentación del caso](caso.pdf)

**La decisión:** Saber si el tablero llegó a tiempo, incluso cuando no hubo corrida.

**En el reporte:** Leé el indicador sobre días esperados y filtrá por semana. En **Evidencia**, distinguí falta de archivo, publicación tardía y reenvío bloqueado.

**Control sin filtros:** **16/20** entregas puntuales, **18/20** publicaciones y **4** duplicados bloqueados en la simulación.

Para abrir el proyecto, extraé el ZIP completo, abrí el archivo `.pbip` y elegí **Actualizar**. Los datos del caso están incorporados y no requieren cuentas ni conexiones externas.

**Pregunta:** ¿puede una persona abrir el tablero a las 08:00 y confiar en que ve la última entrega esperada?

Caso de control operativo con **datos sintéticos**. Simula un flujo de entregas diarias entre el 07/09 y el 02/10/2026. No son registros de infraestructura real ni prueba de ahorros, alertas o despliegues.

## Del evento al indicador

La grilla incluye **una fila por fecha esperada**, aunque el archivo no haya llegado. Ese calendario, no la cantidad de ejecuciones, es el denominador del servicio. El escenario valida las 20 fechas exactas de lunes a viernes (sin feriados simulados), incluidas las que no tienen recepción; el corte fijo es 08:00. Horas locales en formato HH:MM; este ejemplo no cruza la medianoche.

| Estado | Regla |
|---|---|
| A tiempo | Publicación válida a las 08:00 o antes. |
| Tarde | Publicación válida después de las 08:00. |
| Sin archivo | No se registró la recepción del archivo esperado para esa fecha; un reenvío descartado no cuenta como recepción. |
| No publicado | Se recibió un archivo, pero no hay publicación válida registrada. |

**Hallazgo calculado.** Se publicaron a tiempo **16 de 20 entregas (80%)**. Hubo **2 tardías**, **1 sin archivo** y **1 no publicada pese a recibir un archivo**. El escenario registra **7 reintentos** y **4 duplicados bloqueados**, que no cuentan como entregas nuevas. La semana del 14/09 cerró en **60%**.

**Decisión.** Separar las alarmas por ausencia y por fallas tras recepción. Un flujo que se dispara al llegar un correo no puede, por sí solo, detectar que no llegó nada. Comparar el calendario esperado contra las publicaciones confirmadas al corte mediante un control programado. Proponer una publicación por fecha y versión, incorporar el hash del adjunto para evitar reprocesar reenvíos y conservar la última salida válida si falla la nueva. En ambiente de prueba: simular una ausencia, un adjunto inválido y un reenvío exacto; registrar lo esperado y lo observado.

**Límites.** El CSV solo registra el resumen por fecha, no las causas técnicas, hashes ni cada intento. No se calculan tiempos de reparación ni disponibilidad 24/7. Para producción se necesitan reloj unificado, zona horaria explícita, fechas no laborables, registro por evento y una política para rectificaciones.

## Cómo reproducir

```bash
python reproducir.py
python -B -m unittest -v test_caso.py
```

Solo Python 3.9+ y su SQLite integrado. El programa carga el CSV en memoria, ejecuta `queries.sql`, valida los cuatro estados y sus resultados semanales y genera `dashboard.json`. La vista `estado_diario` explica por qué cada fecha suma o no al objetivo.

## Cómo llevarlo a Power BI

Importar `datos.csv` como **Entregas**. Tipar fecha como fecha y las tres horas como hora, respetando nulos. Crear la columna y medidas siguientes:

```dax
Estado =
SWITCH(
    TRUE(),
    ISBLANK(Entregas[recepcion_local]), "Sin archivo",
    ISBLANK(Entregas[publicacion_local]), "No publicado",
    Entregas[publicacion_local] > Entregas[corte_local], "Tarde",
    "A tiempo"
)

Días esperados = COUNTROWS(Entregas)

Días a tiempo =
CALCULATE(COUNTROWS(Entregas), Entregas[Estado] = "A tiempo")

Puntualidad % = DIVIDE([Días a tiempo], [Días esperados])

Días sin publicación =
CALCULATE(COUNTROWS(Entregas), Entregas[Estado] IN { "Sin archivo", "No publicado" })

Duplicados bloqueados = SUM(Entregas[duplicados_bloqueados])
```

Usar tarjetas para puntualidad, días sin publicación y duplicados bloqueados; tendencia semanal y barras para días fuera de compromiso. No usar el número de intentos como denominador. La vista incluida se genera fuera de Power BI; estas instrucciones permiten recrearla allí.
