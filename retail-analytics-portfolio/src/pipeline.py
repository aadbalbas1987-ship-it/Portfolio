"""Online Retail: normaliza el archivo fuente, audita y publica SQLite + CSV."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile
from typing import Iterator

HEADERS = ("InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
           "UnitPrice", "CustomerID", "Country")
COLUMNS = ("source_row", "invoice_id", "stock_code", "description", "quantity",
           "invoice_date", "unit_price_pence", "line_total_pence", "customer_id",
           "country", "is_cancellation", "line_kind", "is_exact_duplicate",
           "unit_price_gbp")
KINDS = ("sale", "cancellation", "adjustment", "no_charge")
PENNY = Decimal("1")
SCHEMA = """
CREATE TABLE sales_lines (
    source_row INTEGER PRIMARY KEY,
    invoice_id TEXT NOT NULL,
    stock_code TEXT NOT NULL,
    description TEXT,
    quantity INTEGER NOT NULL,
    invoice_date TEXT NOT NULL,
    unit_price_pence INTEGER NOT NULL,
    line_total_pence INTEGER NOT NULL,
    customer_id TEXT,
    country TEXT NOT NULL,
    is_cancellation INTEGER NOT NULL CHECK (is_cancellation IN (0,1)),
    line_kind TEXT NOT NULL CHECK (line_kind IN ('sale','cancellation','adjustment','no_charge')),
    is_exact_duplicate INTEGER NOT NULL CHECK (is_exact_duplicate IN (0,1)),
    unit_price_gbp TEXT NOT NULL
);
CREATE TABLE rejected_rows (source_row INTEGER PRIMARY KEY, reason TEXT NOT NULL);
CREATE VIEW kpi_revenue AS
SELECT
  COALESCE(SUM(CASE WHEN line_kind = 'sale' THEN line_total_pence ELSE 0 END),0) AS gross_sales_pence,
  -COALESCE(SUM(CASE WHEN line_kind = 'cancellation' THEN line_total_pence ELSE 0 END),0) AS cancelled_pence,
  COALESCE(SUM(CASE WHEN line_kind IN ('sale','cancellation') THEN line_total_pence ELSE 0 END),0) AS net_sales_pence,
  COALESCE(SUM(CASE WHEN line_kind = 'adjustment' THEN line_total_pence ELSE 0 END),0) AS adjustments_pence,
  COUNT(DISTINCT CASE WHEN line_kind = 'sale' THEN invoice_id END) AS sale_invoices
FROM sales_lines;
"""


class QualityError(ValueError):
    """El archivo no cumple el contrato de datos."""


def row_iterator(path: Path) -> Iterator[tuple]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as file:
            yield from csv.reader(file, strict=True)
        return
    if suffix == ".xlsx":
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise QualityError("Para XLSX: python -m pip install -r requirements.txt") from exc
        from zipfile import BadZipFile
        from openpyxl.utils.exceptions import InvalidFileException
        try:
            book = load_workbook(path, read_only=True, data_only=True)
        except (BadZipFile, InvalidFileException, KeyError) as exc:
            raise QualityError("XLSX inválido o incompleto") from exc
        try:
            sheet = book["Online Retail"] if "Online Retail" in book.sheetnames else book.worksheets[0]
            yield from sheet.iter_rows(values_only=True)
        finally:
            book.close()
        return
    raise QualityError("Formato no soportado: usá .csv o .xlsx")


def text(value: object) -> str:
    return "" if value is None else str(value).strip()


def identifier(value: object) -> str:
    value = text(value)
    if re.fullmatch(r"[0-9]+\.0+", value):
        return value.split(".")[0]
    return value


def decimal(value: object, error: str) -> Decimal:
    value = text(value)
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", value):
        raise QualityError(error)
    try:
        d = Decimal(value)
    except InvalidOperation as exc:
        raise QualityError(error) from exc
    if not d.is_finite() or abs(d) > 10**8 or d.as_tuple().exponent < -12:
        raise QualityError(error)
    return d


def parse_date(value: object) -> str:
    if isinstance(value, datetime) and value.tzinfo is None:
        return value.isoformat(sep=" ", timespec="seconds")
    if isinstance(value, date) and not isinstance(value, datetime):
        return value.isoformat() + " 00:00:00"
    s = text(value)
    try:
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?:[ T][0-9]{2}:[0-9]{2}(?::[0-9]{2})?)?", s):
            return datetime.fromisoformat(s).isoformat(sep=" ", timespec="seconds")
    except ValueError:
        pass
    raise QualityError("fecha_invalida")


def pennies(amount: Decimal) -> int:
    # Se redondea el precio unitario para verlo, pero el total se calcula
    # primero con toda la precisión del precio fuente.
    return int((amount * 100).quantize(PENNY, rounding=ROUND_HALF_UP))


def normalize(row: tuple, positions: dict[str, int], width: int, number: int) -> tuple:
    if len(row) != width:
        raise QualityError("cantidad_columnas_invalida")
    value = {key: row[i] for key, i in positions.items()}
    invoice = identifier(value["InvoiceNo"]).upper()
    code = identifier(value["StockCode"]).upper()
    country = text(value["Country"])
    if not invoice or not code or not country:
        raise QualityError("identificador_o_pais_ausente")
    if not re.fullmatch(r"[0-9A-Z]+", invoice):
        raise QualityError("factura_invalida")
    qty = decimal(value["Quantity"], "cantidad_invalida")
    if qty != qty.to_integral_value() or qty == 0:
        raise QualityError("cantidad_invalida")
    price = decimal(value["UnitPrice"], "precio_invalido")
    # El tope evita valores anómalos y problemas de acumulación de enteros.
    if abs(qty * price) > Decimal("1000000000"):
        raise QualityError("importe_fuera_de_rango")
    timestamp = parse_date(value["InvoiceDate"])
    cancellation = int(invoice.startswith("C"))
    if price == 0:
        kind = "no_charge"
    elif cancellation and qty < 0 and price > 0:
        kind = "cancellation"
    elif invoice.isascii() and invoice.isdigit() and qty > 0 and price > 0:
        kind = "sale"
    else:
        kind = "adjustment"
    return (number, invoice, code, text(value["Description"]) or None, int(qty),
            timestamp, pennies(price), pennies(qty * price), identifier(value["CustomerID"]) or None,
            country, cancellation, kind, 0, format(price.normalize(), "f"))


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_bundle(source: Path, stage: Path, reject_limit: Decimal, *, source_name: str | None = None) -> dict:
    rows = row_iterator(source)
    header = [text(c) for c in next(rows, ())]
    if not all(header.count(field) == 1 for field in HEADERS):
        missing = [h for h in HEADERS if header.count(h) != 1]
        rows.close()
        raise QualityError(f"Columnas obligatorias faltantes o repetidas: {', '.join(missing)}")
    positions = {key: header.index(key) for key in HEADERS}
    counters, rejects, kinds = Counter(), Counter(), Counter()
    seen: set[bytes] = set()
    source_hash = digest(source)
    with closing(rows), closing(sqlite3.connect(stage / "retail.sqlite")) as db, \
            (stage / "sales_lines.csv").open("w", encoding="utf-8", newline="") as sales_file, \
            (stage / "rejected_rows.csv").open("w", encoding="utf-8", newline="") as rejects_file:
        db.executescript(SCHEMA)
        sales, failed = csv.writer(sales_file), csv.writer(rejects_file)
        sales.writerow(COLUMNS)
        failed.writerow(("source_row", "reason"))
        insert = "INSERT INTO sales_lines VALUES (" + ",".join("?" for _ in COLUMNS) + ")"
        for number, row in enumerate(rows, 2):
            if not any(text(v) for v in row):
                counters["blank_rows_skipped"] += 1
                continue
            counters["input_rows"] += 1
            try:
                line = normalize(row, positions, len(header), number)
            except QualityError as exc:
                record = (number, str(exc))
                counters["rejected_rows"] += 1
                rejects[record[1]] += 1
                failed.writerow(record)
                db.execute("INSERT INTO rejected_rows VALUES (?,?)", record)
                continue
            key = hashlib.blake2b(repr(line[1:12] + line[13:]).encode(), digest_size=16).digest()
            repeat = int(key in seen)
            seen.add(key)
            line = line[:12] + (repeat,) + line[13:]
            counters["accepted_rows"] += 1
            counters["missing_customer_rows"] += int(line[8] is None)
            counters["exact_duplicate_rows"] += repeat
            if len(line[13].partition(".")[2]) > 2:
                counters["subpenny_price_rows"] += 1
            kinds[line[11]] += 1
            db.execute(insert, line)
            sales.writerow(line)
        if not counters["accepted_rows"]:
            raise QualityError("No hay filas válidas; no se publicó ningún resultado.")
        rejected_ratio = Decimal(counters["rejected_rows"]) / counters["input_rows"]
        if rejected_ratio > reject_limit:
            raise QualityError(f"Rechazos fuera de tolerancia ({rejected_ratio:.2%} > {reject_limit:.2%}). "
                               "No se publicó ningún resultado.")
        accepted, rejected = (db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                              for t in ("sales_lines", "rejected_rows"))
        if accepted + rejected != counters["input_rows"]:
            raise QualityError("No cierra el conteo de filas.")
        db.execute("CREATE INDEX idx_sales_date_country ON sales_lines(invoice_date, country)")
        db.execute("CREATE INDEX idx_sales_customer ON sales_lines(customer_id)")
        fields = db.execute("SELECT * FROM kpi_revenue")
        kpi = dict(zip((x[0] for x in fields.description), fields.fetchone()))
        if kpi["gross_sales_pence"] - kpi["cancelled_pence"] != kpi["net_sales_pence"]:
            raise QualityError("No cierra la conciliación de ventas.")
        db.commit()
    report = {
        "source": source_name or source.name,
        "sha256": source_hash,
        "currency": "GBP",
        "quality": "observaciones" if (
            counters["rejected_rows"] or counters["missing_customer_rows"] or
            counters["exact_duplicate_rows"] or kinds["adjustment"]
        ) else "ok",
        **{key: counters[key] for key in ("input_rows", "blank_rows_skipped", "accepted_rows",
             "rejected_rows", "missing_customer_rows", "exact_duplicate_rows", "subpenny_price_rows")},
        "reject_limit": str(reject_limit),
        "rejections_by_reason": dict(sorted(rejects.items())),
        "rows_by_line_kind": {k: kinds[k] for k in KINDS},
        "kpi": kpi,
    }
    (stage / "quality.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def run(source: Path, output: Path, reject_limit: Decimal = Decimal("0.25")) -> dict:
    if not reject_limit.is_finite() or not Decimal(0) <= reject_limit <= Decimal(1):
        raise QualityError("--max-reject-rate debe estar entre 0 y 1")
    if output.exists() or output.is_symlink():
        raise QualityError("La carpeta de salida ya existe; elegí otra con --out-dir.")
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".retail-stage-", dir=output.parent))
    try:
        # Parsear y calcular la huella del mismo archivo privado de la corrida.
        # El origen puede ser reemplazado por otro proceso mientras se analiza.
        with tempfile.TemporaryDirectory(prefix="input-", dir=stage) as folder:
            snapshot = Path(folder) / ("payload" + source.suffix)
            with source.open("rb") as original, snapshot.open("wb") as copy:
                shutil.copyfileobj(original, copy)
            report = build_bundle(snapshot, stage, reject_limit, source_name=source.name)
        if output.exists() or output.is_symlink():
            raise QualityError("La carpeta de salida apareció durante la ejecución.")
        stage.rename(output)
        return report
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV o XLSX con columnas del dataset Online Retail")
    parser.add_argument("--out-dir", type=Path, default=Path("output"))
    parser.add_argument("--max-reject-rate", type=Decimal, default=Decimal("0.25"))
    args = parser.parse_args(argv)
    try:
        report = run(args.input, args.out_dir, args.max_reject_rate)
    except (OSError, ValueError, csv.Error, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"{args.out_dir}: {report['accepted_rows']:,} filas aceptadas, "
          f"{report['rejected_rows']:,} revisables; estado {report['quality']}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
