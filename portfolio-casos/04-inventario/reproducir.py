"""Reproduce el diagnóstico de inventario y su evidencia visual."""
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def analizar(datos=ROOT / "datos.csv"):
    with Path(datos).open(encoding="utf-8", newline="") as fh:
        rows = [(r["sku"].strip(), r["categoria"].strip(), *(int(r[k]) for k in
                 ("stock_fisico", "reservado", "unidades_28d", "costo_ars")))
                for r in csv.DictReader(fh)]
    if not rows:
        raise ValueError("El inventario debe incluir al menos un SKU.")
    with sqlite3.connect(":memory:") as db:
        db.execute("""CREATE TABLE inventario (
            sku TEXT NOT NULL PRIMARY KEY CHECK(sku <> ''),
            categoria TEXT NOT NULL CHECK(categoria <> ''),
            stock_fisico INTEGER NOT NULL CHECK(typeof(stock_fisico) = 'integer' AND stock_fisico >= 0),
            reservado INTEGER NOT NULL CHECK(typeof(reservado) = 'integer' AND reservado BETWEEN 0 AND stock_fisico),
            unidades_28d INTEGER NOT NULL CHECK(typeof(unidades_28d) = 'integer' AND unidades_28d >= 0),
            costo_ars INTEGER NOT NULL CHECK(typeof(costo_ars) = 'integer' AND costo_ars >= 0)
        )""")
        db.executemany("INSERT INTO inventario VALUES (?, ?, ?, ?, ?, ?)", rows)
        db.executescript((ROOT / "queries.sql").read_text(encoding="utf-8"))
        total, riesgo, quiebres, capital = db.execute("SELECT * FROM resumen").fetchone()
        categorias = db.execute("SELECT * FROM por_categoria ORDER BY en_riesgo DESC, categoria").fetchall()
        capitales = db.execute("""SELECT categoria, capital_sin_demanda_ars FROM por_categoria
            WHERE capital_sin_demanda_ars > 0 ORDER BY capital_sin_demanda_ars DESC, categoria""").fetchall()
        if sum(r[1] for r in categorias) != riesgo or sum(r[1] for r in capitales) != capital:
            raise ValueError("El detalle por categoría no reconcilia con los totales.")
    nota_quiebres = (
        "Atender los dos quiebres primero" if quiebres == 2 else
        "Atender el quiebre primero" if quiebres == 1 else
        f"Atender primero los {quiebres} quiebres" if quiebres else "No se registran quiebres"
    )
    if capitales:
        categoria, valor = capitales[0]
        nota_capital = f"revisar {categoria} antes de volver a comprar: ARS {valor:,} sin demanda en 28 días."
        insight = f"{nota_quiebres}; {nota_capital.replace(',', '.')}"
    else:
        insight = f"{nota_quiebres}; no hay capital disponible en SKU sin ventas en 28 días."
    return {
        "eyebrow": "04 / INVENTARIO",
        "title": "Stock inmovilizado y riesgo de quiebre",
        "subtitle": "Cobertura por SKU y decisiones de reposición | corte: 30/09/2026",
        "source": f"Datos sintéticos · {total} SKU · demanda observada en los últimos 28 días",
        "kpis": [["SKU en riesgo", str(riesgo), "Quiebre o cobertura inferior a 7 días"],
                 ["SKU en quiebre", str(quiebres), "Con demanda y sin unidades libres"],
                 ["Sin demanda", f"ARS {capital:,}".replace(",", "."), "Capital disponible sin ventas en 28 días"]],
        "charts": [
            {"kind": "bar", "title": "SKU en riesgo por categoría",
             "labels": [r[0] for r in categorias], "values": [r[1] for r in categorias], "unit": "SKU"},
            {"kind": "bar", "title": "Capital disponible sin demanda",
             "labels": [r[0] for r in capitales], "values": [r[1] / 1000 for r in capitales], "unit": "miles de ARS"}
        ],
        "insight": insight
    }

if __name__ == "__main__":
    model = analizar()
    (ROOT / "dashboard.json").write_text(json.dumps(model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Inventario: controles OK; dashboard.json regenerado.")
