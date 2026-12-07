# Andrés Díaz | Portafolio de análisis de datos

**Finanzas · SQL · Python · BI**

Trabajo desde la pregunta de negocio hasta la validación del dato. Este repositorio reúne cinco casos reproducibles y una presentación de mi forma de trabajar. El caso de ventas usa datos públicos; los demás son laboratorios con datos ficticios, no resultados de empresas reales.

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

Los tableros PNG se generan desde los resultados. No son capturas de Power BI ni se incluyen archivos PBIX. Cada caso documenta la fuente, las reglas de cálculo y los límites. No se incluyen credenciales, archivos de trabajo ni historial de otros repositorios.

## Verificación local

Instalá las dependencias del [proyecto base](retail-analytics-portfolio/README.md) y ejecutá `python verificar.py` desde la raíz para verificar enlaces, pruebas y resultados de los laboratorios. Con `--retail-db RUTA_A_RETAIL.SQLITE` también se recalcula el caso de ventas. Usá `--render` si tenés Pillow, ReportLab y las fuentes requeridas para regenerar los PDFs y tableros. Las pruebas son de laboratorio; no se conectan a Odoo, IMAP ni a cuentas externas.
