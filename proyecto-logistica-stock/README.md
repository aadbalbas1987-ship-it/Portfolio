# Brújula Hogar · Centro de decisiones de stock

**Español** · [English](README.en.md)

Laboratorio de Nexo Avance con una **empresa ficticia**, cinco sucursales (Norte, Centro, Sur, Oeste y Este), un centro logístico, cuatro SKU y dos vehículos. Ventas, pedidos no atendidos, costos, matrículas omitidas, zonas, distancias y plazos son supuestos de laboratorio. **No se usaron ni se publican datos de empresas reales.** No genera compras, guías ni despachos reales.

## Tres decisiones que podés defender

| Escenario | Señal | Decisión en el modelo |
|---|---|---|
| **Trasladar antes de comprar** | Norte tiene 24 unidades y vende 8 al día; son 3 días físicos. Punto de pedido: 56. | Trasladar 48 desde Centro sin bajar de su reserva de 72. Posición confirmada: 72; propuesta: comprar 24 al alcanzar el punto en dos días. No confundir tránsito con stock físico. |
| **Comprar por caja** | Centro: 21 unidades, demanda de 7 por día, proveedor en 4 días, objetivo 70. | Comprar hoy. Brecha 49; el mínimo válido por caja de 12 es 60. Queda 11 por encima del objetivo: es una alerta de redondeo, no un error. |
| **Ventas enmascaradas por quiebre** | Sur: 35 ventas en 7 días, 3 días sin stock, 21 pedidos distintos no atendidos. | Comparar 5/día por ventas vs 8/día con demanda observada. Compra: 48 vs 84. En el segundo caso faltan 25 unidades antes de la primera llegada si no se consigue reposición urgente. |

El **mínimo** es el colchón (demanda × días de seguridad); el **punto de pedido**, demanda durante la espera más el colchón; el **objetivo**, demanda durante espera + intervalo hasta revisar de nuevo + colchón. El **stock medio** es el promedio de siete saldos de cierre observados, no un límite. La **cobertura (DOH)** se calcula con demanda por día y se separa del stock físico cuando hay un traslado previsto. Pedidos no atendidos históricos se usan **solo** como señal de demanda, no se restan una segunda vez del inventario. La demanda es constante por modo y no modela probabilidades. La proyección consume demanda desde el día 1; las recepciones llegan al comienzo de su día; un negativo representa unidades pendientes acumuladas, no stock físico bajo cero.

## Red de cinco sucursales

La tabla de red muestra 20 combinaciones SKU/sucursal, 7 días de ventas y demanda no atendida, cobertura, mínimos/máximos y alertas de quiebre, riesgo y sobrestock. El CD retiene una reserva por SKU. Distribuye el excedente hasta el objetivo, **priorizando quiebre, baja cobertura y luego pedidos no atendidos**. La compra residual se redondea al múltiplo de caja. Escenarios de sucursal y red completa son ejercicios separados; no se suman los traslados del simulador a las rutas del CD.

## Tarifa por viaje: desglose

1. **Personal:** sueldo mensual ficticio de chofer y ayudante ÷ horas productivas. Se carga el tiempo de manejo, preparación, descarga y espera. Cargas y provisiones se aplican aparte; horas extraordinarias agregan solo el recargo sintético al costo base ya contado.
2. **Kilómetros:** todos los tramos, incluido regreso. Gasóleo según consumo cargado/vacío; peajes por tramo; mantenimiento y cubiertas por km.
3. **Vehículo y estructura:** seguro, tributos del vehículo, guarda, amortización lineal sobre valor de compra menos residual y administración. Se asignan por horas productivas.
4. **Indexación:** las bases de octubre son ficticias. Se aplica **una sola vez** el ICT general **+2,51 % mensual de noviembre de 2026**. No se vuelven a subir por separado gasoil ni peajes. [Tabla original FADEEAC, alojada por ATC Rosario](https://atc-rosario.com.ar/wp-content/uploads/2021/02/30-11-NOVIEMBRE-2026.pdf) · [Publicación](https://atc-rosario.com.ar/category/indices-costos/indice-mensual-fadeeac/). **No es un arancel ni una tarifa comercial.**
5. **Precio ilustrativo antes de impuestos:** (costo ajustado + contingencia de 5 %) ÷ (1 − margen de 15 % sobre venta). La contingencia no es costo ya incurrido; el margen no es un recargo de 15 % sobre costo.

Se comparan las mismas **365 unidades**, cinco destinos completos: cinco viajes directos (**ARS 361.744,43**) frente a dos viajes consolidados (**ARS 279.430,13**). Diferencia simulada **ARS 82.314,30** (aprox. 22,8 %). El motor compara exhaustivamente las familias descritas, no todas las redes posibles. Respeta kg, m³, horarios de recepción, disponibilidad del vehículo y jornada máxima ficticia. No se imputó el costo íntegro del viaje a cada sucursal.

## Reproducir

```text
python src/run.py
python src/test_model.py
```

Requiere Python 3.10+ sin paquetes adicionales. Las bases están en `data/escenarios.json` y `data/red.json`; `data/resultados.json` se regenera y alimenta la web. La evidencia de pruebas está en `evidence/pruebas.txt`. Los valores simulados no deben usarse para despachar, cotizar transporte real, liquidar sueldos ni comprar.

## Contingencia: el camión no sale

Compará utilitario solo, traslado lateral y contratación externa con las **mismas 256 unidades comprometidas**. La cotización externa se contrasta con el margen esperado de pedidos que se cancelarían y el costo logístico; el techo ficticio es **ARS 345.185,55**. [Método, decisión y orden de salida](docs/contingencia.md).
