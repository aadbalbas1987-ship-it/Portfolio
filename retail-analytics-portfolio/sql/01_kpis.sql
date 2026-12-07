-- ¿Cuánto se vendió y cuánto se anuló? 100 peniques = 1 GBP.
SELECT gross_sales_pence / 100.0 AS gross_sales_gbp,
       cancelled_pence / 100.0 AS cancelled_gbp,
       net_sales_pence / 100.0 AS net_sales_gbp,
       adjustments_pence / 100.0 AS adjustments_gbp,
       sale_invoices,
       ROUND(gross_sales_pence / (100.0 * NULLIF(sale_invoices, 0)), 2) AS avg_gross_ticket_gbp
FROM kpi_revenue;
