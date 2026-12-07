-- Desafío resuelto: top 5 códigos por neto en cada país.
-- Códigos administrativos pueden aparecer: no hay maestro de productos.
WITH product_sales AS (
  SELECT country, stock_code, SUM(line_total_pence) AS net_pence
  FROM sales_lines
  WHERE line_kind IN ('sale','cancellation')
  GROUP BY country, stock_code
), ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY country ORDER BY net_pence DESC, stock_code) AS position
  FROM product_sales
  WHERE net_pence > 0
)
SELECT country, position, stock_code, net_pence/100.0 AS net_gbp
FROM ranked
WHERE position <= 5
ORDER BY country, position;
