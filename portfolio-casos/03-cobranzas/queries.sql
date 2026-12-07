-- SQLite. Una fila por factura. Cobrado significa cobrado acumulado hasta el corte.
-- name: base
CREATE TEMP VIEW saldos AS
SELECT *, importe_ars - cobrado_al_corte_ars AS saldo,
       CAST(julianday(cfg.corte)-julianday(vencimiento) AS INTEGER) AS dias_mora
FROM cartera CROSS JOIN cfg WHERE emision <= cfg.corte;
-- name: kpis
SELECT SUM(saldo) AS saldo_total,
       SUM(CASE WHEN dias_mora>0 THEN saldo ELSE 0 END) AS saldo_vencido,
       SUM(CASE WHEN dias_mora>60 THEN saldo ELSE 0 END) AS saldo_mas_60,
       SUM(saldo>0) AS facturas_abiertas,
       SUM(importe_ars) AS facturado,
       SUM(cobrado_al_corte_ars) AS cobrado,
       SUM(dias_mora>60 AND saldo>0) AS facturas_mas_60
FROM saldos;
-- name: tramos
WITH categorias AS (
 SELECT CASE WHEN dias_mora<=0 THEN 0 WHEN dias_mora<=30 THEN 1
             WHEN dias_mora<=60 THEN 2 ELSE 3 END AS tramo, saldo
 FROM saldos
)
SELECT tramo, SUM(saldo) FROM categorias GROUP BY tramo ORDER BY tramo;
-- name: carteras
SELECT cartera, SUM(saldo) AS saldo_mas_60
FROM saldos WHERE dias_mora>60 AND saldo>0 GROUP BY cartera
ORDER BY saldo_mas_60 DESC, cartera;
