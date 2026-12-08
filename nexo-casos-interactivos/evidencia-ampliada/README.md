# Nexo Avance · Evidencia ampliada

[English](README.en.md)

Seis conjuntos **íntegramente ficticios** preparados para las demos de Andrés Antolín Díaz Balbás. No contienen registros de empresas, clientes ni proveedores reales. Importes en ARS; archivos CSV UTF-8. Las versiones interactivas aplican cortes y simulaciones; estos archivos conservan los datos de entrada completos.

| Caso | Grano y regla de lectura |
| --- | --- |
| [Ventas](data/ventas.csv) | Una fila por día y canal operativo. Octubre completo y noviembre hasta el día 20; para comparar, el mismo día de corte en ambos. Neto = bruto − anulaciones. |
| [Compras](data/compras.csv) | Una línea por orden. 0 indica recepción completa no registrada; el modelo no simula recepciones parciales. |
| [Cobranzas](data/cobranzas.csv) | Una factura, al corte del 30 de noviembre de 2026. Los días de mora no bajan de cero. |
| [Inventario](data/inventario.csv) | Un SKU por código. Disponible = físico − reservas. Sin ventas observadas no se calcula cobertura. |
| [Entrega de datos](data/entrega.csv) | Un archivo; tiempos en minutos desde medianoche. −1 significa etapa no observada. La puntualidad se evalúa por hora de validación. |
| [Conciliación](data/conciliacion.csv) | Un lote del cierre de noviembre. Los códigos de motivo representan hipótesis del escenario ficticio, no un diagnóstico general. |
