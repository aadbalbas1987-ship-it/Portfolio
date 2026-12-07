# Guion de 90 segundos · Caso de portafolio

**Problema.** Una automatización que carga lo primero que llega puede reemplazar un tablero confiable con un archivo incompleto.

**Decisión.** No publicar por el solo hecho de recibir. Validar el lote, conciliar los importes y conservar lo último que sí pasó.

1. Abrí la demo local y mostrales **Lote válido: ARS 100.000**.
2. Cambiá a **Archivo rechazado**. Mostrá el mismo importe y abrí **V11 · Cuadre monetario** para explicar la causa.
3. Cambiá a **Lote corregido**. Mostrá las facturas y el nuevo total **ARS 125.000**.
4. Cambiá a **Reenvío exacto**. Mostrá que el ID activo no cambió y que quedó el intento en el historial.

**Cierre.** El valor del proyecto no es solo el tablero: es poder saber qué se cargó, qué se bloqueó y qué versión está viendo cualquiera que toma una decisión.

**Qué decir tal cual:** “Este caso usa datos sintéticos. Probé localmente que se conserva el último lote válido y que un reenvío no duplica publicaciones. La ruta IMAP/n8n y el archivo de Power BI requieren ejecutar la integración en el entorno indicado”. Si completás y guardás evidencia de la integración, actualizá ese último enunciado.
