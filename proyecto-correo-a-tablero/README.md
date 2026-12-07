# Nexo Avance · Del correo al tablero

**Español** · [English](README.en.md)

**Un archivo malo no debe cambiar un tablero bueno.** Laboratorio con facturas, direcciones de correo y credenciales exclusivamente ficticias. No hay conexión a Odoo, Gmail ni empresas reales. No publiques estos servicios de laboratorio en Internet.

## Miralo antes de instalar

Abrí **Demo - Del correo al tablero.html** en Chrome o Edge (extraé el ZIP desde el Explorador). Probá los cuatro botones:

| Paso | Resultado que debe verse | Total del último lote |
|---|---|---:|
| CSV válido | Publicado | ARS 100.000 |
| CSV dañado | Rechazado por cuadre monetario | ARS 100.000 |
| CSV corregido | Publicado | ARS 125.000 |
| Mismo CSV reenviado | Ignorado por huella repetida | ARS 125.000 |

La demo muestra **evidencia generada por el programa** con SQLite; no es una captura de Power BI ni una simulación de datos recibidos por el correo real. En “Historial y controles” podés abrir el motivo y ver cada control. El JSON bruto está en `evidence/ejecucion-sintetica.json`.

## Probar el núcleo en Windows: solo Python

En PowerShell, abierto en esta carpeta (Python 3.10 o más nuevo):

```powershell
py src/prove.py
py src/server.py
```

Abrí **http://127.0.0.1:8080/**. En una segunda consola, ejecutá **de a una** estas líneas; actualizá el panel después de cada paso. El archivo SQLite queda en `estado/`.

```powershell
py src/lab.py ingest fixtures/01-valido.csv --at 2026-12-07T09:00:00-03:00
py src/lab.py ingest fixtures/02-danado.csv --at 2026-12-07T09:01:00-03:00
py src/lab.py ingest fixtures/03-corregido.csv --at 2026-12-07T09:02:00-03:00
py src/lab.py ingest fixtures/03-corregido.csv --at 2026-12-07T09:03:00-03:00
```

Si repetís desde cero, usá otro archivo con `--db estado/otra-prueba.sqlite` para el CLI; para el servidor configurá la misma ruta con `$env:NEXO_SQLITE = "estado/otra-prueba.sqlite"` antes de arrancarlo. El comando `prove.py` siempre usa una base temporal nueva.

## Flujo integrado: Docker, n8n, correo, PostgreSQL y Power BI

1. Cerrá el servidor Python local si está usando el puerto 8080. Con Docker Desktop o Docker Engine y Compose activos: `docker compose up -d --build`.
2. Abrí **http://127.0.0.1:5678/**, inicializá la cuenta local de n8n e importá los dos JSON de `workflows/`. Creá la credencial de GreenMail de prueba y asociala al disparador. [Guía n8n + IMAP](docs/00-correo-n8n.md).
3. Con la ingesta activa, enviá **un archivo a la vez** con `py src/send_demo.py 01`, luego `02`, `03` y de nuevo `03`. Esperá que aparezca cada evento antes de enviar el siguiente. El SMTP es local y el destinatario está fijado a `laboratorio@nexo.test`.
4. Abrí **http://127.0.0.1:8080/** y revisá el historial. Para Power BI Desktop, la [guía de BI](docs/02-power-bi.md) trae consultas Power Query, medidas DAX y tema. Conectá a PostgreSQL en `127.0.0.1:55432`, base `nexo`, con el usuario de solo lectura `report_reader`. En Power BI en modo Importación, presioná **Actualizar** tras cada correo; no hay una publicación programada.
5. `docker compose down` detiene el laboratorio. Conserva los volúmenes. No uses `down -v` salvo si realmente querés borrar el estado de pruebas.

**Nota de fechas:** los archivos de ejemplo corresponden al 7 de diciembre de 2026, para que la prueba sea repetible. Si los enviás otro día la entrega tardía se marca como aviso, no como rechazo. El vigilante comprueba el período del día local hasta las 18:00 ART; no depende de que IMAP haya recibido algo. Registra el aviso, no manda alertas externas.

## Matriz de 15 controles

| Control | Implementación y límite |
|---|---|
| V01 Llegada al corte | Aviso por entrega tardía; vigilante independiente detecta un día sin lote válido. |
| V02 Origen | Casilla, carpeta y remitente esperados. El campo From por sí solo no autentica a nadie. |
| V03 Adjunto | CSV UTF-8 legible, 256 KiB, nombre acotado y contenido no vacío. |
| V04 Esquema | Columnas completas, sin encabezados repetidos ni extras. |
| V05 Tipos | Fechas ISO, un período diario y montos de hasta dos decimales. |
| V06 Moneda | Solo ARS y una unidad de cuenta. |
| V07 Reenvío | SHA-256 más índice único para no volver a publicar bytes ya aceptados. |
| V08 Facturas | Sin IDs repetidos dentro del lote. |
| V09 Sucursal | Cruce con catálogo ficticio; no inventa una sucursal. |
| V10 Conteo | Se conoce el total leído y no hay publicación parcial si falla una fila. El laboratorio no genera archivo de rechazos por fila. |
| V11 Cuadre | Bruto menos descuento por factura y suma contra el total declarado. El total de control lo informa el lote; no es conciliación bancaria. |
| V12 Volumen | Contra el último día completo anterior. Marca para revisar sin bloquear si sale de 50–200 %. |
| V13 Aislamiento | Transacción de escritura, con reversión si falla el candidato. |
| V14 Paquete | Huella y filas normalizadas completas antes de activar el lote. |
| V15 Fuente y tablero | Python reconcilia el candidato contra SQL antes de activarlo. Contrastar Power BI visualmente es un paso adicional de aceptación. |

## Evidencia y alcance

- Verificado con Python y SQLite: 16 pruebas, incluyendo cuatro intentos simultáneos, rechazo, corrección, reenvío y una escritura inconsistente simulada que se revierte.
- Verificados los JSON de n8n y la preparación del adjunto con una entrada simulada. Los workflows se entregan desactivados, sin credenciales reales.
- Verificado también con un PostgreSQL temporal real: lotes, duplicados concurrentes y permisos del usuario de solo lectura. La cadena completa con Docker/n8n/IMAP y el refresco en Power BI Desktop necesitan verificación donde esas aplicaciones estén disponibles. No se incluye un PBIX.
- Referencias: [Docker en n8n](https://docs.n8n.io/hosting/installation/docker/), [GreenMail](https://greenmail-mail-test.github.io/greenmail/), [Power BI y PostgreSQL](https://learn.microsoft.com/power-query/connectors/postgresql).
