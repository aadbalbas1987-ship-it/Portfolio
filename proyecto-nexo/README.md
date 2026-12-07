# Nexo | Centro de control gerencial

**Español** · [English](README.en.md)

**Proyecto insignia de Andrés Díaz · Power BI, Python y SQL**

El comercio vende más, pero no dispone de suficiente caja para las próximas semanas. Nexo integra ventas, cobranzas, compras, proveedores e inventario para decidir qué cobro adelantar, qué orden se puede reprogramar y qué reposición conviene proteger.

| Evidencia del caso | Resultado de la simulación |
|---|---:|
| Venta neta octubre → noviembre | $9.947.520 → $17.959.800 (+80,55 %) |
| Margen bruto de noviembre | $5.948.800 (33,12 %) |
| Caja al 30/11/2026 | $1.200.000 |
| Piso de caja en 13 semanas, Base | −$13.989.500 · 5 cierres bajo cero |
| Piso, escenario Combinado | −$8.383.100 · 3 cierres bajo cero |
| Mejora del piso | $5.606.400 · el déficit **no** desaparece |

![Vista gerencial de la demo web](vistas/00-gerencia.jpg)

## Explorá la demo

[Descargá la demo interactiva](Nexo%20-%20Demo%20interactiva.zip) y abrí el HTML extraído en tu navegador. Funciona sin internet. En **Tesorería**, probá **Combinado** y abrí **FV-0073** u **OC-0026** en el detalle.

[Ver presentación ejecutiva (PDF)](Nexo%20-%20Caso%20gerencial.pdf) · [Vista de Tesorería](vistas/03-tesoreria.jpg) · [Resultados de los controles](datos/conciliacion.json)

Las imágenes de esta página son de la demo web, no de Power BI Desktop. La edición editable para Power BI se preparó por separado y no se publica hasta probar su recarga y sus cifras en Desktop.

## Caso de decisión

- **Adelantar FV-0073.** Mueve una cobranza por $3.128.400 al 3/12, sujeta a confirmación del cliente.
- **Diferir OC-0026.** Mueve un compromiso planificado de $2.478.000 del 4/12 al 22/12. El SKU NX07 en Centro tiene 7 unidades, frente a mínimo 5 y 3 vendidas en noviembre. Es un candidato, no una garantía de cobertura.
- **Proteger OC-0025.** NX01 está en quiebre en Norte. Mantener su reposición evita usar inventario crítico como variable de ajuste.
- **Siguiente decisión:** incluso combinado, queda un mínimo de −$8,38 M. Hace falta un segundo plan de liquidez: cobros adicionales confirmados, negociación de vencimientos o fondeo. Ninguno se da por aprobado en la simulación.

## Cómo se sostiene

- **El modelo editable de Power BI se diseñó con 18 tablas, 27 relaciones y 49 medidas DAX.** Sucursal, producto y calendario se comparten donde corresponde. Las fechas del flujo usan una dimensión de 13 semanas independiente del período de ventas. Una fila de venta equivale a una factura monolínea en esta demo; no se cruzan hechos para sumarlos.
- **Trazabilidad documental.** Ventas y cobros se concilian por `Factura`; compras y pagos, por `Orden`; las recepciones y salidas impactan kardex. Una orden abierta aparece como flujo planificado, no como cuenta por pagar. Las fechas de las alternativas no cambian los importes ni el saldo al finalizar el horizonte.
- **18 controles de conciliación en SQLite:** duplicados, integridad, netos, cobros y pagos al corte, saldos por documento, existencia y valorización, separación de obligaciones y compromisos, balance de apertura y consistencia por escenario. No es una auditoría externa.
- **Alcance:** montos en ARS nominales sin IVA, datos 100 % sintéticos. Pronóstico operativo determinista, no es una proyección probabilística ni incluye nuevas ventas futuras, servicio de deuda o impuestos no simulados. Los costos operativos de apertura se sintetizan por sucursal; el saldo se deriva de apertura más movimientos. El riesgo se mide sobre cierres semanales, no sobre mínimos diarios.

## Reproducir

Desde la carpeta del proyecto, con Python 3.10+ y sin paquetes adicionales:

```bash
python src/generar.py
python src/web.py
```

`datos/conciliacion.json` deja las cifras por escenario y el resultado de cada prueba. Los archivos CSV son la fuente auditable; no se publican datos laborales, correos, usuarios, credenciales ni configuraciones locales.

### Modelo en una vista

```mermaid
flowchart LR
    subgraph Operación
      A[Facturas de venta] --> B[Cobros aplicados]
      C[Órdenes recibidas] --> D[Pagos aplicados]
      A --> E[Salidas de stock]
      C --> F[Recepciones]
      E --> G[Kardex]
      F --> G
    end
    A --> H[Cartera conciliada]
    B --> H
    C --> H
    D --> H
    H --> I[Caja proyectada: 13 semanas]
    J[Órdenes abiertas] --> I
    K[Saldo de caja al corte] --> I
    G --> L[Inventario por SKU y sucursal]
    I --> M[Centro de control gerencial]
    L --> M
```
