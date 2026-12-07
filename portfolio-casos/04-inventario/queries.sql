-- La tabla inventario proviene del CSV sintético. Enteros ARS sin impuestos.
CREATE VIEW diagnostico AS
WITH base AS (
    SELECT *, stock_fisico - reservado AS disponible,
           CASE WHEN unidades_28d > 0
                THEN ROUND(28.0 * (stock_fisico - reservado) / unidades_28d, 2)
           END AS dias_cobertura
    FROM inventario
)
SELECT *, CASE
    WHEN unidades_28d = 0 THEN 'sin demanda observada'
    WHEN disponible = 0 THEN 'quiebre'
    WHEN 28 * disponible < 7 * unidades_28d THEN 'cobertura baja'
    ELSE 'sin alerta'
END AS estado, disponible * costo_ars AS capital_disponible_ars
FROM base;

CREATE VIEW resumen AS
SELECT COUNT(*) AS sku_total,
       SUM(estado IN ('quiebre', 'cobertura baja')) AS en_riesgo,
       SUM(estado = 'quiebre') AS en_quiebre,
       SUM(CASE WHEN estado = 'sin demanda observada'
                THEN capital_disponible_ars ELSE 0 END) AS capital_sin_demanda_ars
FROM diagnostico;

CREATE VIEW por_categoria AS
SELECT categoria, SUM(estado IN ('quiebre', 'cobertura baja')) AS en_riesgo,
       SUM(CASE WHEN estado = 'sin demanda observada'
                THEN capital_disponible_ars ELSE 0 END) AS capital_sin_demanda_ars
FROM diagnostico
GROUP BY categoria;
