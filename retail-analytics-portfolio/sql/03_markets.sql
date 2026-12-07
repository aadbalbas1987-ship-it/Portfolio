-- ¿Qué países concentran las ventas? El campo es país del cliente, no de despacho.
WITH by_country AS (
  SELECT country, SUM(line_total_pence) AS gross_pence,
         COUNT(DISTINCT invoice_id) AS invoices
  FROM sales_lines WHERE line_kind = 'sale'
  GROUP BY country
)
SELECT country, gross_pence/100.0 AS gross_gbp, invoices,
       ROUND(100.0*gross_pence / NULLIF(SUM(gross_pence) OVER (),0),2) AS share_pct
FROM by_country
ORDER BY gross_pence DESC, country
LIMIT 10;
