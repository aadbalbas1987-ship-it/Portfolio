-- Una fila por fecha esperada, sea que haya llegado archivo o no.
CREATE VIEW estado_diario AS
SELECT *, CASE
    WHEN recepcion_local IS NULL THEN 'Sin archivo'
    WHEN publicacion_local IS NULL THEN 'No publicado'
    WHEN publicacion_local > corte_local THEN 'Tarde'
    ELSE 'A tiempo'
END AS estado
FROM entregas;

CREATE VIEW resumen AS
SELECT COUNT(*) AS dias_esperados,
       SUM(estado = 'A tiempo') AS a_tiempo,
       SUM(estado = 'Tarde') AS tarde,
       SUM(estado = 'Sin archivo') AS sin_archivo,
       SUM(estado = 'No publicado') AS no_publicado,
       SUM(CASE WHEN intentos > 1 THEN intentos - 1 ELSE 0 END) AS reintentos,
       SUM(duplicados_bloqueados) AS duplicados_bloqueados
FROM estado_diario;

CREATE VIEW semanal AS
SELECT strftime('%W',fecha) AS semana, MIN(fecha) AS inicio,
       COUNT(*) AS dias_esperados, SUM(estado = 'A tiempo') AS a_tiempo,
       ROUND(100.0 * SUM(estado = 'A tiempo') / COUNT(*), 1) AS sla_pct
FROM estado_diario
GROUP BY strftime('%Y-%W',fecha);
