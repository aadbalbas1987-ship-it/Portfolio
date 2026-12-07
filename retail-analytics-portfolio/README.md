# Retail Analytics | Del dato al tablero

**Español** · [English](README.en.md)

Proyecto de portfolio de **Andrés Antolín Díaz Balbás**. Analiza ventas y cancelaciones de un comercio electrónico del Reino Unido usando datos históricos públicos. El objetivo no es solo hacer un tablero: es demostrar de dónde sale cada cifra y qué hacer cuando los datos no cierran.

**Pregunta de negocio:** ¿En qué meses y países se concentran las ventas netas y dónde pesan más las cancelaciones?

```text
UCI Online Retail (XLSX) → Python: validar y clasificar → SQLite: analizar con SQL
                                              └───────→ CSV → Power BI
```

## Empezá acá

Desde la carpeta del proyecto, en Bazzite o cualquier equipo con Python 3.11+:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.pipeline data/sample_synthetic.csv --out-dir output-demo
```

Primero abrí el informe de calidad en `output-demo/`. Esta muestra es **ficticia**: sirve para practicar y comprobar reglas antes de usar datos reales. Si repetís la corrida, elegí otro nombre de salida para no pisar la anterior. En Windows, activá el entorno con `.venv\Scripts\Activate.ps1`.

Después probá con los datos reales. Bajá el archivo con el primer comando, o extraelo manualmente desde la [ficha oficial de UCI](https://archive.ics.uci.edu/dataset/352/online+retail) en lugar de hacer esa descarga.

```bash
python -m src.download_uci "data/raw/Online Retail.xlsx"
python -m src.pipeline "data/raw/Online Retail.xlsx" --out-dir output-uci
```

## Hojas de ruta

| Parte | Qué vas a poder explicar |
|---|---|
| [Práctica SQL](docs/01-sql.md) | Agrupar ventas con `GROUP BY`, calcular ratios con denominador explícito y revisar cancelaciones. |
| [Power BI](docs/02-power-bi.md) | Armar un modelo con calendario, medidas en GBP y un tablero que cuadre con SQLite. |
| [Automatización n8n](docs/03-n8n.md) | Recibir un CSV de prueba por IMAP, comprobar su esquema y diseñar el paso a validación por lotes. |
| [Evidencia de ejecución](docs/04-evidencia.md) | Números que podés reproducir y comparar. |
| [Fuentes y referencias](docs/fuentes.md) | Datos, definiciones y proyectos públicos usados como referencia. |

## Cómo leer los números

La corrida calcula la huella SHA-256 y procesa la misma copia temporal de la entrada. La copia no se publica ni se incluye en Git.

Una fila representa una **línea de factura**, no una factura completa. Las cantidades y los importes cancelados se conservan con su signo. Para este ejercicio, **ventas netas comerciales = ventas clasificadas + cancelaciones clasificadas**; ajustes y registros sin cargo se muestran aparte. No es un cálculo contable de utilidad ni de flujo de caja. El archivo no trae costos, así que no presentamos margen. No deducimos que dos líneas idénticas sean un error: se señalan para revisión.

El dataset llega solo hasta el 9 de diciembre de 2011: **no compares ese diciembre incompleto directamente con un mes entero**. Si falta identificador de cliente, la línea puede contar para ventas, pero no para un KPI de clientes identificados.

## Para defenderlo en una entrevista

Mostrá una consulta mensual, explicá el signo de una cancelación y elegí un número del tablero para rastrearlo hasta el archivo fuente. Lo que suma no es decir «sé n8n»: es poder mostrar cómo te enterarías si un archivo llegó incompleto y por qué no sobrescribirías la última salida válida.
