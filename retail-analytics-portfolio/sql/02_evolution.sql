-- ¿Cómo varió el neto entre meses observados? El último mes de UCI es parcial.
WITH monthly AS (
  SELECT SUBSTR(invoice_date,1,7) AS month,
         SUM(line_total_pence) AS net_pence
  FROM sales_lines
  WHERE line_kind IN ('sale','cancellation')
  GROUP BY 1
), comparison AS (
  SELECT *, LAG(net_pence) OVER (ORDER BY month) AS prior_observed_pence
  FROM monthly
)
SELECT month, net_pence/100.0 AS net_gbp,
       ROUND(100.0*(net_pence-prior_observed_pence)/NULLIF(prior_observed_pence,0),2)
         AS change_vs_prior_observed_pct
FROM comparison
ORDER BY month;
