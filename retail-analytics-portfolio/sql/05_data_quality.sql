-- ¿Cuánto cambiaría el resultado si los exactos fueran duplicados de captura?
-- No los descartamos automáticamente: una coincidencia no prueba un error.
SELECT line_kind, COUNT(*) AS accepted_rows,
       SUM(customer_id IS NULL) AS missing_customer_rows,
       SUM(is_exact_duplicate) AS flagged_exact_repeats,
       SUM(line_total_pence) AS all_pence,
       SUM(CASE WHEN is_exact_duplicate = 0 THEN line_total_pence ELSE 0 END) AS sensitivity_pence
FROM sales_lines
GROUP BY line_kind
ORDER BY line_kind;
