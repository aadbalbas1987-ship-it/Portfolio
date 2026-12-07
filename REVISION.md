# Revisión de la primera edición

**Español** · [English](REVISION.en.md)

Edición preparada para mostrar el trabajo sin publicar datos sensibles. Se verificó el proyecto en un entorno local con datos públicos o ficticios. No se probó contra ERP, correo real ni servicios de producción.

| Proyecto | Falla o riesgo revisado | Corrección y prueba |
| --- | --- | --- |
| 01 · Ventas | Una sustitución del archivo de entrada podía separar la huella del contenido procesado. | Se procesa una copia temporal de cada lote y se calcula su huella sobre esa misma copia. Una prueba reemplaza la fuente y comprueba la trazabilidad. La corrida pública de 541.909 líneas conservó sus importes. |
| 02 · Compras | La comparación por fecha podía fallar con formatos alternativos; el hallazgo estaba escrito para una sola versión de la muestra. | Se exige fecha canónica, se validan columnas e identificadores y se calcula el hallazgo desde la consulta. Se probaron filas incompletas, fechas y cambios de familia. |
| 03 · Cobranzas | Una cartera nueva podía desaparecer del gráfico aunque contara en el saldo total. | Se deriva el gráfico de las carteras presentes, se valida el corte y se comprueba que los importes concilien. Se probaron carteras nuevas, saldos parciales e importes inválidos. |
| 04 · Inventario | Reservas incoherentes o unidades fraccionarias podían distorsionar la cobertura. | Se rechazan reservas superiores al stock y unidades incompatibles con el contrato de la fuente; se verificó el umbral de cobertura y el caso de stock cero. |
| 05 · Calidad | Un día faltante podía quedar disimulado por una fecha fuera de calendario, y un corte distinto podía alterar el SLA. | Se verifica el calendario completo, la hora fija, el orden de eventos y el tratamiento de reintentos y duplicados. |
| 06 · Presentación | El material podía confundirse con métricas de una empresa o con una integración en producción. | Se revisó la separación entre experiencia, ejemplo ficticio y prototipo; no se exponen registros de trabajo. |

## Cómo comprobar la edición

`python verificar.py` ejecuta las 28 pruebas locales, comprueba enlaces y valida la forma de los gráficos. Para recalcular ventas, generá la base desde el proyecto base y pasala con `--retail-db`; para regenerar las piezas visuales, agregá `--render` con las dependencias de presentación. Al reproducir la fuente histórica, las 541.909 líneas y los importes agregados se mantienen.

**Límites actuales:** cuatro casos son laboratorios. La estructura de los cinco proyectos editables de Power BI se verificó contra 141 esquemas publicados por Microsoft; los controles de datos están junto a cada caso. IMAP, alertas y publicación continua son un plan de laboratorio, no un despliegue ejecutado. Si se agregan datos externos al ejercicio, revisar sus permisos, su contrato y sus campos antes de importarlos.
