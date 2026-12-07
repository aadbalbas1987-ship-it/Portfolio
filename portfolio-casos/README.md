# Andrés Díaz | Portafolio de análisis de datos

Cinco casos sobre decisiones concretas y una presentación personal. Cada caso empieza con una pregunta, muestra el resultado y termina con el control que permite confiar en ese número y la decisión que tomaría.

| Caso | Pregunta que resuelve | Evidencia |
| --- | --- | --- |
| **01 · Ventas** | ¿Qué mercado aportó más venta neta sin confundir devoluciones con ventas? | [Caso y SQL](01-retail/) · [Tablero](01-retail/tablero.png) · [PDF](01-retail/caso.pdf) |
| **02 · Compras** | ¿Qué proveedor y qué familia conviene revisar primero? | [Caso y SQL](02-compras/) · [Tablero](02-compras/tablero.png) · [PDF](02-compras/caso.pdf) |
| **03 · Cobranzas** | ¿Qué parte del saldo está vencida y dónde priorizar la gestión? | [Caso y SQL](03-cobranzas/) · [Tablero](03-cobranzas/tablero.png) · [PDF](03-cobranzas/caso.pdf) |
| **04 · Inventario** | ¿Qué reponer y qué stock conviene revisar antes de volver a comprar? | [Caso y SQL](04-inventario/) · [Tablero](04-inventario/tablero.png) · [PDF](04-inventario/caso.pdf) |
| **05 · Calidad** | ¿Cuándo puede el usuario confiar en que el tablero está actualizado? | [Caso y SQL](05-calidad/) · [Tablero](05-calidad/tablero.png) · [PDF](05-calidad/caso.pdf) |
| **06 · Presentación** | ¿Cómo convierto una necesidad de negocio en una regla auditable? | [Enfoque y límites](06-presentacion/) · [Presentación personal](06-presentacion/presentacion-andres-diaz.pdf) |

## Qué hay en el portafolio

- **Caso 01:** resultados del dataset público UCI Online Retail. El archivo original no se guarda aquí. La preparación se hace con el [proyecto base](../retail-analytics-portfolio/).
- **Casos 02 a 05:** laboratorios reproducibles con datos inventados. No representan resultados de empresas reales.
- **Tableros:** imágenes generadas a partir de los resultados calculados, con un diseño por caso. No son capturas de Power BI ni contienen archivos PBIX. Las guías indican cómo reconstruir los indicadores en Power BI.
- **Especial:** experiencia profesional descrita sin identificar empresas o registros, más un ejemplo ficticio de conciliación.

## Reproducibilidad

Dentro de cada carpeta ejecutá su `reproducir.py` siguiendo el README. El caso 01 recibe la ruta a la base SQLite generada por el proyecto base. Los casos simulados traen su propia fuente CSV. El resultado común es `dashboard.json`. Desde este índice, `python render.py` regenera los PNG con Pillow y `python build_pdfs.py` regenera los PDFs si también está instalado ReportLab. El generador usa DejaVu Sans; en Linux las fuentes deben estar disponibles en la ruta indicada en cada script.

**Privacidad:** esta edición solo contiene material revisado, fuentes públicas y datos sintéticos. No agregar archivos de trabajo, credenciales ni salidas con datos privados, aunque el caso los admita como entrada.
