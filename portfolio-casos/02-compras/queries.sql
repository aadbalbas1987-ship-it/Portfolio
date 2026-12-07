-- SQLite. Entradas: compras(linea, proveedor, familia, fecha_compromiso, fecha_recibida);
-- fecha_recibida puede ser NULL o estar vacía. cfg(corte) contiene una única fecha ISO.
-- name: estado
CREATE TEMP VIEW estado AS
SELECT *,
       CASE WHEN NULLIF(fecha_recibida,'') <= cfg.corte
            THEN CASE WHEN fecha_recibida <= fecha_compromiso THEN 'puntual' ELSE 'tardia' END
            WHEN fecha_compromiso < cfg.corte THEN 'abierta_vencida'
            ELSE 'abierta_no_vencida' END AS situacion,
       CASE WHEN NULLIF(fecha_recibida,'') <= cfg.corte AND fecha_recibida > fecha_compromiso
            THEN CAST(julianday(fecha_recibida)-julianday(fecha_compromiso) AS INTEGER) END AS dias_atraso
FROM compras CROSS JOIN cfg;
-- name: kpis
SELECT COUNT(*) AS total,
       SUM(situacion IN ('puntual','tardia')) AS recibidas,
       SUM(situacion='puntual') AS puntuales,
       SUM(situacion='tardia') AS tardias,
       SUM(situacion='abierta_vencida') AS abiertas_vencidas,
       AVG(dias_atraso) AS atraso_promedio
FROM estado;
-- name: proveedores
SELECT proveedor,
       ROUND(100.0*SUM(situacion='puntual')/
             NULLIF(SUM(situacion IN ('puntual','tardia')),0),1) AS puntualidad,
       SUM(situacion IN ('puntual','tardia')) AS recibidas,
       SUM(situacion='tardia') AS tardias
FROM estado GROUP BY proveedor ORDER BY proveedor;
-- name: familias
SELECT familia, SUM(situacion='tardia') AS tardias
FROM estado GROUP BY familia ORDER BY tardias DESC, familia;
-- name: tardias_proveedor_familia
SELECT familia, COUNT(*)
FROM estado WHERE proveedor=? AND situacion='tardia'
GROUP BY familia ORDER BY COUNT(*) DESC, familia;
