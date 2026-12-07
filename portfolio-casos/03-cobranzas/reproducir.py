"""Reconstruye los KPI y gráficos del caso de cobranzas. Python 3.10+, sin dependencias."""
import csv
import json
import re
import sqlite3
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
CORTE = "2026-10-31"
COLUMNAS = ("factura", "cartera", "emision", "vencimiento", "importe_ars", "cobrado_al_corte_ars")

def ars(x):
    return f"ARS {x:,}".replace(",", ".")

def main():
    rows = []
    with (BASE / "cartera.csv").open(encoding="utf-8", newline="") as f:
        raw = csv.DictReader(f)
        if tuple(raw.fieldnames or ()) != COLUMNAS:
            raise ValueError("Esquema de cartera incompatible")
        for r in raw:
            if None in r or any(r[k] is None for k in COLUMNAS):
                raise ValueError(f"Fila {raw.line_num}: cantidad de campos incorrecta")
            factura, cartera, emision, vence, total, cobrado = (r[k].strip() for k in COLUMNAS)
            if not factura or not cartera:
                raise ValueError(f"Fila {raw.line_num}: factura y cartera son obligatorias")
            total, cobrado = int(total), int(cobrado)
            fecha_emision, fecha_vence = date.fromisoformat(emision), date.fromisoformat(vence)
            if fecha_emision.isoformat() != emision or fecha_vence.isoformat() != vence:
                raise ValueError(f"Fila {raw.line_num}: fecha debe usar AAAA-MM-DD")
            if not (0 <= cobrado <= total) or fecha_vence < fecha_emision:
                raise ValueError("Importe, cobro o fecha inválidos")
            rows.append((factura, cartera, emision, vence, total, cobrado))
    sql = dict(re.findall(r"(?ms)^-- name: (\w+)\n(.*?)(?=^-- name: |\Z)",
                          (BASE / "queries.sql").read_text(encoding="utf-8")))
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE cartera(factura TEXT PRIMARY KEY NOT NULL, cartera TEXT, emision TEXT, vencimiento TEXT, importe_ars INTEGER, cobrado_al_corte_ars INTEGER)")
        db.execute("CREATE TABLE cfg(corte TEXT)")
        db.execute("INSERT INTO cfg VALUES (?)", (CORTE,))
        db.executemany("INSERT INTO cartera VALUES (?,?,?,?,?,?)", rows)
        db.execute(sql["base"])
        total, vencido, mayor_60, abiertas, facturado, cobrado, prioritarias = db.execute(sql["kpis"]).fetchone()
        tramos = dict(db.execute(sql["tramos"]).fetchall())
        carteras = dict(db.execute(sql["carteras"]).fetchall())
    assert len(rows) == 18 and abiertas == 16
    assert total == facturado - cobrado == sum(tramos.values()) == 1685000
    assert vencido == sum(tramos[i] for i in (1, 2, 3)) == 1160000
    assert mayor_60 == sum(carteras.values()) == 475000
    assert carteras["A"] == 250000
    etiquetas_cartera = sorted(set("ABCD") | carteras.keys())
    result = {
        "eyebrow": "03 / COBRANZAS",
        "title": "Prioridad de cobro",
        "subtitle": "Saldo pendiente y antigüedad de mora a una fecha fija",
        "source": "Datos sintéticos · 18 facturas · corte 31/10/2026 · ARS corrientes",
        "kpis": [["Saldo abierto", ars(total), f"{abiertas} facturas con saldo"],
                 ["Saldo vencido", ars(vencido), f"{100*vencido/total:.1f}".replace(".", ",") + " % del abierto"],
                 ["Más de 60 días", ars(mayor_60), f"{prioritarias} facturas prioritarias"]],
        "charts": [
            {"kind": "bar", "title": "Saldo por tramo de mora", "labels": ["Al día", "1–30", "31–60", "61+"],
             "values": [tramos.get(i, 0)/1000 for i in range(4)], "unit": "mil ARS"},
            {"kind": "bar", "title": "Mora de 61+ días por cartera", "labels": ["Cartera " + k for k in etiquetas_cartera],
             "values": [carteras.get(k, 0)/1000 for k in etiquetas_cartera], "unit": "mil ARS"}],
        "insight": "Cartera A concentra ARS 250.000 de los ARS 475.000 con más de 60 días: empezar por esa factura y revisar su situación."
    }
    (BASE / "dashboard.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Cobranzas OK: {abiertas} facturas abiertas, saldos conciliados y {prioritarias} facturas con mora de 61+ días.")

if __name__ == "__main__":
    main()
