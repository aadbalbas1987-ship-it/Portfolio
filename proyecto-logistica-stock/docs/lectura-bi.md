# Cómo exponerlo en Excel, SQL o Power BI

- **stock_red.csv**: tabla de control por sucursal y SKU. Importá los tipos numéricos con configuración de punto decimal. En un tablero de alerta, filtrá `risk=quiebre`; compará `transfer_cd` y `purchase_gap`. **No sumes DOH entre SKU**; se interpreta por fila, con una unidad de demanda coherente.
- **costos_viaje.csv**: una fila por viaje y plan. Para comparar, elegí **un plan** por vez; sumar ambos duplicaría las unidades, porque representan alternativas para entregar lo mismo.
- **costos_componentes.csv**: detalle de costo de octubre por plan y viaje. Cruzalo por `plan + viaje` con la tabla de viajes. No unas el costo total al detalle y después lo sumes, porque se repetiría una vez por componente. El ajuste de noviembre aparece en la tabla de viajes y los componentes redondeados pueden diferir unos centavos del subtotal.
- **Secuencia de presentación:** mostrale a alguien Sur con stock bajo y demanda no atendida; pasá a la reserva del CD; compará los planes con la misma entrega; abrí una de las rutas y explicá por qué los sueldos y la espera pesan aunque los km no cambien.
- Esto entrega CSV listos para importar y una demo web, **no un PBIX**. Los tipos, relaciones y medidas deben verificarse en Power BI Desktop si se crea ese archivo.
