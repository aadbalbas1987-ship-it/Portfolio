-- Ejecutar sobre retail.sqlite generado por el proyecto base.
-- 1. Ventas netas en meses completos.
SELECT substr(invoice_date,1,7) AS mes, SUM(line_total_pence) AS neto_p
FROM sales_lines
WHERE invoice_date >= '2011-06-01' AND invoice_date < '2011-12-01'
  AND line_kind IN ('sale','cancellation')
GROUP BY mes ORDER BY mes;

-- 2. Países fuera del Reino Unido, noviembre.
SELECT country, SUM(line_total_pence) AS neto_p
FROM sales_lines
WHERE invoice_date >= '2011-11-01' AND invoice_date < '2011-12-01'
  AND country <> 'United Kingdom' AND line_kind IN ('sale','cancellation')
GROUP BY country ORDER BY neto_p DESC, country LIMIT 5;

-- 3. Conciliación y definición del denominador.
SELECT gross_sales_pence, cancelled_pence, net_sales_pence, sale_invoices
FROM kpi_revenue;
