# Andrés Díaz | Portafolio de análisis de datos

**Español** · [English](README.en.md)

**Finanzas · SQL · Python · BI**

Trabajo desde la pregunta de negocio hasta la validación del dato. Este repositorio reúne cinco casos reproducibles y una presentación de mi forma de trabajar. El caso de ventas usa datos públicos; los demás son laboratorios con datos ficticios, no resultados de empresas reales.

## Del correo al tablero

**[Laboratorio de ingesta y calidad](proyecto-correo-a-tablero/README.md)**: 15 controles, publicación atómica y reenvío sin duplicados. Datos ficticios, evidencia reproducible y una demo navegable que muestra por qué un adjunto inválido no reemplaza el último lote válido.

## Proyecto insignia

**[Nexo · Centro de control gerencial](proyecto-nexo/)** integra ventas, compras, inventario, cobranzas y pagos. El caso simula una empresa que vende más pero prevé un déficit de caja; muestra qué decisiones cambian el calendario y permite revisar los documentos que las explican.

[Demo interactiva](proyecto-nexo/Nexo%20-%20Demo%20interactiva.zip) · [Presentación ejecutiva](proyecto-nexo/Nexo%20-%20Caso%20gerencial.pdf)

## Qué podés explorar

| Caso | Decisión |
| --- | --- |
| [01 · Ventas con contexto](portfolio-casos/01-retail/) | Comparar venta neta y cancelaciones sin confundir meses incompletos. |
| [02 · Entregas a tiempo](portfolio-casos/02-compras/) | Separar entregas tardías de compras abiertas ya vencidas. |
| [03 · Prioridad de cobro](portfolio-casos/03-cobranzas/) | Identificar saldos vencidos y concentraciones por cartera. |
| [04 · Inventario](portfolio-casos/04-inventario/) | Distinguir riesgo de quiebre de capital sin demanda observada. |
| [05 · Calidad de datos](portfolio-casos/05-calidad/) | Medir si el tablero llegó a tiempo, incluso cuando no hubo corrida. |
| [06 · Antes de mostrar el número](portfolio-casos/06-presentacion/) | Conocer mi método con un ejemplo ficticio de conciliación. |

[Índice de tableros y PDFs](portfolio-casos/) · [Proyecto base de Retail Analytics](retail-analytics-portfolio/)

Cada caso incluye un **proyecto editable de Power BI**, una vista ejecutiva y una página de evidencia. El índice reúne los archivos descargables, las fuentes y los controles de cada indicador. El material no contiene credenciales, archivos de trabajo ni historial de otros repositorios.

## Verificación local

Instalá las dependencias del [proyecto base](retail-analytics-portfolio/README.md) y ejecutá `python verificar.py` desde la raíz para verificar enlaces, pruebas y resultados de los laboratorios. Con `--retail-db RUTA_A_RETAIL.SQLITE` también se recalcula el caso de ventas. Usá `--render` si tenés Pillow, ReportLab y las fuentes requeridas para regenerar los PDFs y tableros. Las pruebas son de laboratorio; no se conectan a Odoo, IMAP ni a cuentas externas.

## Logística y reposición

**[Brújula Hogar](proyecto-logistica-stock/README.md)**. Cinco sucursales y un CD ficticios: políticas de stock, compra por cajas y dos planes de distribución con desglose de sueldos, costos y tarifa.
