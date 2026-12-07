# Evidencia de ejecución

**Español** · [English](04-evidencia.en.md)

## Muestra sintética (incluida)

| Control | Resultado |
|---|---:|
| Filas recibidas | 8 |
| Filas aceptadas | 7 |
| Filas apartadas | 1 |
| Filas con repetición exacta señalada | 1 |
| Filas sin identificador de cliente | 2 |
| Ventas brutas | GBP 13.01 |
| Cancelaciones (magnitud) | GBP 2.50 |
| Ventas netas | GBP 10.51 |
| Ajustes (se muestran aparte) | GBP −1.50 |

El conteo cierra: 8 = 7 + 1. La cifra comercial también: GBP 13.01 − GBP 2.50 = GBP 10.51. La muestra no sirve para inferir tendencias: está hecha para demostrar qué hace el flujo con datos raros.

**Pruebas de aceptación:** archivos CSV y XLSX, importes en libras, rechazo por encabezado incorrecto, bloqueo si se supera el umbral de rechazos, preservación de una salida anterior y ejecución de las consultas SQL. También se comprobó la integridad de la base SQLite generada.

## Datos reales: UCI Online Retail

Corrida reproducida con el XLSX oficial (SHA-256: `43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d`).

- **541.909 líneas procesadas**, sin rechazos de formato. Entre ellas, **135.080** no tienen ID de cliente y **5.268** son repeticiones exactas señaladas, no eliminadas. Que no haya rechazos no significa que todos los datos sean confiables para todos los análisis.
- **GBP 9.758.809,99 de ventas netas comerciales**, según las reglas del proyecto: GBP 10.655.622,48 en ventas clasificadas menos GBP 896.812,49 en cancelaciones. El cálculo conserva las repeticiones señaladas y excluye los ajustes.
- **84,60 % de la venta bruta** corresponde al Reino Unido. El mayor mes completo fue noviembre de 2011, con **GBP 1.461.756,25 netas**. Diciembre de 2011 solo tiene nueve días de cobertura: su variación contra noviembre no es evidencia de caída de demanda.

Reproducí las cifras con `sql/01_kpis.sql`, `sql/02_evolution.sql`, `sql/03_markets.sql` y el reporte `quality.json`.
