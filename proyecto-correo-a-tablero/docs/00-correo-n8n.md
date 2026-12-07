# Del buzón local al tablero: n8n e IMAP

**Solo datos sintéticos.** GreenMail es un servidor de correo de prueba; enseñamos IMAP sin conectar Gmail, Outlook ni una casilla de la empresa. El tablero consume solo lotes aprobados por Python. Los JSON importados llegan desactivados y sin credenciales.

## 1. Arrancá el laboratorio

Desde la raíz, iniciá el Compose indicado en el README y abrí `http://localhost:5678`. El usuario que n8n pida para su interfaz es local y diferente del usuario IMAP.

Importá `workflows/01-imap-ingesta.json` con **Import from File**. En **Correo local (IMAP)**, creá una credencial de tipo IMAP con:

| Campo | Valor del simulador |
|---|---|
| User | `laboratorio@nexo.test` |
| Password | `nexo-lab-mail-only` |
| Host | `greenmail` |
| Port | `3143` |
| SSL/TLS | Desactivado **solo** en esta red local |
| Allow Self-Signed Certificates | Desactivado |

No agregues ese usuario a GitHub ni reutilices esta contraseña en ningún otro lugar. Usá `greenmail` en el nodo, no `localhost`: el nodo se ejecuta dentro de otro contenedor.

Guardá el nodo, iniciá **Listen for test event** o ejecutá el flujo en modo prueba y mandá el correo **después** de que esté escuchando. Se lee `INBOX` en modo **Resolved**. El workflow no marca ni borra correos: registra el último UID que vio, por lo que dejarlos sin leer no implica que se reintenten solos. Si una ejecución se pierde, reenviá el archivo como un correo nuevo; Python deduplica por contenido. No es acuse de recibo IMAP garantizado.

## 2. Enviá un adjunto desde el simulador

Usá el emisor indicado por el README si está disponible. Alternativamente, desde la raíz ejecutá lo siguiente reemplazando `RUTA-AL-CSV` por el archivo de prueba que elijas:

```bash
python3 - RUTA-AL-CSV <<'PY'
from email.message import EmailMessage
from pathlib import Path
import smtplib, sys

path = Path(sys.argv[1])
message = EmailMessage()
message['From'] = 'ventas@nexo.test'
message['To'] = 'laboratorio@nexo.test'
message['Subject'] = 'Lote sintético Nexo'
message.set_content('Correo de laboratorio; el cuerpo no dispara instrucciones.')
message.add_attachment(path.read_bytes(), maintype='text', subtype='csv', filename=path.name)
with smtplib.SMTP('127.0.0.1', 3025, timeout=5) as smtp:
    smtp.send_message(message)
print('Enviado al SMTP local:', path.name)
PY
```

Corré cada prueba por separado; si usás el modo manual, volvé a poner el flujo a escuchar antes de cada envío. No abras el mensaje en un lector de correo mientras probás: el trigger busca mensajes sin leer.

| Archivo | Resultado que debés buscar en el nodo final |
|---|---|
| `01-valido.csv` | `status: published`. Aparece una versión apta para el tablero. |
| `02-danado.csv` | `status: rejected`. La versión anterior no cambia. |
| `03-corregido.csv` | `status: published`. El lote corregido puede reemplazar al anterior. |
| Reenviá el mismo `03-corregido.csv` sin editarlo | `status: duplicate`. No publica otra versión. |

El nodo Code exige un remitente y exactamente un adjunto de hasta 256 KiB. Lee bytes con `this.helpers.getBinaryDataBuffer()` (funciona aunque n8n guarde el binario como referencia), no interpreta el cuerpo ni nombres de archivo como comandos. Envía solo **nombre, bytes Base64, remitente y datos del buzón** a `http://validator:8080/ingest`. El remitente del encabezado es un dato de prueba, no una identidad autenticada: Python verifica la lista local permitida, pero en producción además hace falta validar la identidad del remitente y proteger el endpoint. Prefiltrar adjuntos no convierte a la casilla en un antivirus. El límite de 256 KiB se verifica después de descargar el binario, no protege por sí solo a IMAP de adjuntos grandes.

El validador diferencia `published`, `rejected` y `duplicate` aunque los tres respondan HTTP 200: éxito HTTP no significa publicación. El nodo reintenta fallos de transporte; si se agotan los reintentos, consultá la instancia y reenviá desde GreenMail. No se guarda el payload de ejecuciones terminadas en el historial de n8n; revisá el resultado mientras dura la prueba manual y usá el registro de calidad del validador para auditar los resultados.

## 3. Agregá el control de ausencia

Importá `workflows/02-vigilancia.json`, que tiene un disparador manual y otro programado. **Probar ahora** consulta `/health` y luego manda `{}` a `/watch`. Interpretá el segundo retorno: `pending` antes del límite, `missing` si venció la ventana sin lote válido, `received` cuando llegó. El instante exacto lo define el validador según la configuración del README.

Si querés ejecutarlo cada cinco minutos, publicá el workflow **solo en este laboratorio**. No envía mensajes fuera de la máquina; el estado es visible en el nodo mientras se prueba manualmente y en el registro que implemente el validador. Si el validador está caído, el chequeo del servicio falla; eso es distinto de confirmar que falta un lote. Desactivalo y bajá el Compose al terminar.

## Referencias primarias y alcance

- [Email Trigger (IMAP)](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.emailimap/)
- [Acceso al buffer binario en Code](https://docs.n8n.io/code/cookbook/code-node/get-binary-data-buffer/)
- [Schedule Trigger](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.scheduletrigger/)
- [HTTP Request](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)

Validado en este entorno: estructura estática de los JSON y comportamiento del nodo Code mediante pruebas simuladas. La cadena GreenMail → n8n requiere ejecutar Compose en una máquina con Docker o Podman; no se declara verificada en vivo.
