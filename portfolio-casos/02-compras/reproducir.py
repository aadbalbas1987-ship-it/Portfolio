"""Reconstruye los KPI y gráficos del caso de compras. Python 3.10+, sin dependencias."""
import csv
import json
import re
import sqlite3
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
CORTE = "2026-10-31"
COLUMNAS = ("linea", "proveedor", "familia", "fecha_compromiso", "fecha_recibida")

def main():
    with (BASE / "compras.csv").open(encoding="utf-8", newline="") as f:
        raw = csv.DictReader(f)
        if tuple(raw.fieldnames or ()) != COLUMNAS:
            raise ValueError("Esquema de compras incompatible")
        rows = []
        for r in raw:
            if None in r or any(r[k] is None for k in COLUMNAS):
                raise ValueError(f"Fila {raw.line_num}: cantidad de campos incorrecta")
            linea, proveedor, familia, compromiso, recibida = (r[k].strip() for k in COLUMNAS)
            if not all((linea, proveedor, familia)):
                raise ValueError(f"Fila {raw.line_num}: línea, proveedor y familia son obligatorios")
            for valor in (compromiso,) + ((recibida,) if recibida else ()):
                if date.fromisoformat(valor).isoformat() != valor:
                    raise ValueError(f"Fila {raw.line_num}: fecha debe usar AAAA-MM-DD")
            rows.append((linea, proveedor, familia, compromiso, recibida))
    sql = dict(re.findall(r"(?ms)^-- name: (\w+)\n(.*?)(?=^-- name: |\Z)",
                          (BASE / "queries.sql").read_text(encoding="utf-8")))
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE compras(linea TEXT PRIMARY KEY NOT NULL, proveedor TEXT, familia TEXT, fecha_compromiso TEXT, fecha_recibida TEXT)")
        db.execute("CREATE TABLE cfg(corte TEXT)")
        db.execute("INSERT INTO cfg VALUES (?)", (CORTE,))
        db.executemany("INSERT INTO compras VALUES (?,?,?,?,?)", rows)
        db.execute(sql["estado"])
        total, entregadas, puntuales, tardias, vencidas, demora = db.execute(sql["kpis"]).fetchone()
        proveedores = db.execute(sql["proveedores"]).fetchall()
        familias = db.execute(sql["familias"]).fetchall()
        detalle_b = db.execute(sql["tardias_proveedor_familia"], ("Proveedor B",)).fetchall()
    assert (total, entregadas, puntuales, tardias, vencidas) == (24, 20, 14, 6, 2)
    assert abs(demora - 22 / 6) < 1e-9
    assert sum(x[1] for x in familias) == tardias
    assert proveedores[1] == ("Proveedor B", 40.0, 5, 3)
    if detalle_b == [("Embalajes", 3)]:
        insight = "Proveedor B entregó a tiempo solo 2 de 5 líneas; sus 3 tardanzas fueron de embalajes. Revisar esa familia antes de generalizar."
    else:
        detalle = ", ".join(f"{familia}: {n}" for familia, n in detalle_b)
        insight = f"Proveedor B entregó a tiempo 2 de 5 líneas. Distribución de sus tardanzas: {detalle}."
    result = {
        "eyebrow": "02 / COMPRAS",
        "title": "Entregas a tiempo",
        "subtitle": "Cumplimiento de proveedores y pendientes al cierre de octubre",
        "source": "Datos sintéticos · 24 líneas de compra · corte 31/10/2026",
        "kpis": [["Puntualidad", f"{100*puntuales/entregadas:.0f} %", "14 de 20 líneas recibidas"],
                 ["Atraso promedio", f"{demora:.1f}".replace(".", ",") + " días", "Solo 6 líneas tardías"],
                 ["Pendientes vencidas", str(vencidas), "No incluidas en puntualidad"]],
        "charts": [
            {"kind": "bar", "title": "Puntualidad por proveedor", "labels": [x[0] for x in proveedores],
             "values": [x[1] for x in proveedores], "unit": "%"},
            {"kind": "bar", "title": "Entregas tardías por familia", "labels": [x[0] for x in familias],
             "values": [x[1] for x in familias], "unit": "líneas"}],
        "insight": insight
    }
    (BASE / "dashboard.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Compras OK: 24 líneas, 20 recibidas, 70 % a tiempo y 2 abiertas vencidas.")

if __name__ == "__main__":
    main()
