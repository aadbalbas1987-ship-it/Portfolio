# Power BI Desktop: reporte de ventas y trazabilidad

El tablero del navegador es el recorrido base. Esta guía es la integración
opcional en Power BI Desktop para el backend PostgreSQL. No incluye PBIX ni
imágenes atribuidas a Power BI: la conexión, el render y el aspecto final se
verifican en Desktop después de construir el informe.

## 1. Conectar en modo Importar

1. Levantá PostgreSQL e inicializá el esquema de la guía de instalación.
   Procesá el primer fixture con **ese backend**: las corridas de SQLite no
   se copian automáticamente a PostgreSQL.
2. Usá Power BI Desktop en la misma máquina que expone PostgreSQL. Los
   archivos `bi/VentasVigentes.pq` y `bi/Lotes.pq` apuntan a
   `localhost:55432`, base `nexo`. El puerto es para el laboratorio local;
   no lo publiques en Internet.
3. En **Transformar datos**, creá una **Consulta en blanco**. Abrí el
   **Editor avanzado**, reemplazá su contenido con `bi/VentasVigentes.pq`
   y llamá a la consulta **VentasVigentes**. Repetí con `bi/Lotes.pq` y
   nombrala **Lotes**. Estas consultas SELECT se ejecutan en modo Importar.
4. En el diálogo del conector elegí autenticación **Base de datos**, usuario
   `report_reader` y la contraseña local que configuraste. No uses la
   cuenta administradora, no pegues la clave en M y no autorices consultas
   distintas de las dos SELECT del laboratorio.
5. Seleccioná **Cerrar y aplicar**. Si Desktop pide que apruebes una
   consulta nativa, comprobá que solo lee la vista correspondiente. Usá
   **Inicio → Actualizar** después de procesar cada fixture; Importar no
   refleja cambios en tiempo real. Si el conector advierte que el servidor
   no admite cifrado, no aceptes tráfico sin cifrar para servidores
   remotos; limitá cualquier excepción al laboratorio en loopback.

Las consultas deben permanecer **sin relación directa**. VentasVigentes
muestra únicamente lo vigente; Lotes contiene un registro por lote o intento
según el registro del backend. Relacionarlas por período en ambos sentidos
puede propagar filtros ambiguos. No sumes `Lotes[total_net]` como ventas.

## 2. Construir dos páginas

En **Modelado → Nueva medida**, copiá de `bi/medidas.dax` una medida a la
vez. Creá las tres primeras en **VentasVigentes** y las dos últimas en
**Lotes**. Si tu configuración DAX usa punto y coma como separador,
sustituí las comas de los argumentos.

| Página | Visuales recomendados | Decisión |
| --- | --- | --- |
| **01 · Ventas vigentes** | Segmentadores de período y moneda (selección única para moneda), tarjetas de Neto vigente, Facturas visibles y Filas vigentes, columnas del neto por sucursal, matriz con sucursal, factura y neto. | ¿Qué cifra está activa y qué sucursal explica el saldo? |
| **02 · Control de lotes** | Segmentadores propios de período y status; tarjetas de Lotes registrados y Último correo registrado; tabla de fecha/hora UTC, período, status, archivo, filas y mensaje, ordenada de más nuevo a más viejo. | ¿Qué llegó y por qué un lote no reemplazó lo vigente? |

Si querés una base visual uniforme, importá `bi/nexo-theme.json` desde **Ver → Temas → Buscar temas**.
Usá azul oscuro para navegación, turquesa para importes validados y ámbar
para destacar incidencias, siempre acompañado del texto del estado. Formateá
Neto vigente con dos decimales sin fijar un símbolo a otra moneda. La marca de recepción
se importa en UTC. Para la
captura, conservá visibles el período y la moneda elegidos.

## 3. Prueba de aceptación

Sobre una base limpia y con el mismo período y moneda seleccionados:

| Paso | Neto vigente esperado | Qué comprobar en Control de lotes |
| --- | ---: | --- |
| Procesar el primer lote válido y actualizar | 100.000,00 | El lote inicial figura registrado. |
| Procesar un reemplazo inválido y actualizar | 100.000,00 | El rechazo es visible y no modifica las ventas activas. |
| Procesar un reemplazo válido y actualizar | 125.000,00 | El nuevo lote quedó activo sin sumar el anterior. |

Si las cifras no coinciden, revisá primero el backend y el filtro de moneda.
Si el modelo queda vacío, ejecutá la primera SELECT desde PostgreSQL con el
usuario de lectura y verificá que se abrió la misma base y puerto. Para
documentar el proyecto, tomá capturas de ambas páginas **después** de esta
prueba y comprobá que no aparezcan credenciales, datos reales ni rutas
personales.

Referencia: [Conector PostgreSQL de Power Query (Microsoft Learn)](https://learn.microsoft.com/power-query/connectors/postgresql).
