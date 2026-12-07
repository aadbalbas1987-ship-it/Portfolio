-- ¿Qué proporción de clientes identificados hizo más de una compra?
WITH orders_by_customer AS (
  SELECT customer_id, COUNT(DISTINCT invoice_id) AS orders
  FROM sales_lines
  WHERE line_kind = 'sale' AND customer_id IS NOT NULL
  GROUP BY customer_id
)
SELECT COUNT(*) AS identified_customers,
       COALESCE(SUM(orders >= 2),0) AS recurring_customers,
       ROUND(100.0*COALESCE(SUM(orders >= 2),0)/NULLIF(COUNT(*),0),2) AS pct_recurring
FROM orders_by_customer;
