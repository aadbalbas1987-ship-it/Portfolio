"""Reproduce el tablero de puntualidad y calidad de una carga simulada."""
import csv
import json
import sqlite3
from datetime import date, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INICIO, FIN = date(2026, 9, 7), date(2026, 10, 2)
CORTE = "08:00"
DIAS_ESPERADOS = frozenset(
    d.isoformat() for n in range((FIN - INICIO).days + 1)
    if (d := INICIO + timedelta(days=n)).weekday() < 5
)

def analizar(datos=ROOT / "datos.csv"):
    with Path(datos).open(encoding="utf-8", newline="") as fh:
        rows = [(date.fromisoformat(r["fecha"]).isoformat(), r["corte_local"],
                 r["recepcion_local"] or None, r["publicacion_local"] or None,
                 int(r["intentos"]), int(r["duplicados_bloqueados"]))
                for r in csv.DictReader(fh)]
    fechas = [r[0] for r in rows]
    if len(set(fechas)) != len(fechas):
        raise ValueError("Hay fechas duplicadas en el calendario de entregas.")
    faltantes, extras = DIAS_ESPERADOS - set(fechas), set(fechas) - DIAS_ESPERADOS
    if faltantes or extras:
        raise ValueError(f"Calendario inválido: faltantes {sorted(faltantes)}, extras {sorted(extras)}.")
    for fecha, corte, recepcion, publicado, intentos, duplicados in rows:
        if corte != CORTE:
            raise ValueError(f"{fecha}: el corte esperado es {CORTE}.")
        for t in (recepcion, publicado):
            if t is not None:
                try:
                    valido = len(t) == 5 and time.fromisoformat(t).isoformat(timespec="minutes") == t
                except ValueError:
                    valido = False
                if not valido:
                    raise ValueError(f"{fecha}: las horas deben usar el formato HH:MM.")
        if intentos < 0 or (intentos > 0) != (recepcion is not None):
            raise ValueError(f"{fecha}: intentos inconsistentes con la recepción.")
        if duplicados < 0:
            raise ValueError(f"{fecha}: los duplicados bloqueados no pueden ser negativos.")
        if publicado and (not recepcion or publicado < recepcion):
            raise ValueError(f"{fecha}: publicación anterior a la recepción o sin recepción.")
    with sqlite3.connect(":memory:") as db:
        db.execute("""CREATE TABLE entregas (
            fecha TEXT PRIMARY KEY, corte_local TEXT NOT NULL,
            recepcion_local TEXT, publicacion_local TEXT,
            intentos INTEGER NOT NULL CHECK(intentos >= 0),
            duplicados_bloqueados INTEGER NOT NULL CHECK(duplicados_bloqueados >= 0)
        )""")
        db.executemany("INSERT INTO entregas VALUES (?,?,?,?,?,?)", rows)
        db.executescript((ROOT / "queries.sql").read_text(encoding="utf-8"))
        total, a_tiempo, tarde, sin_archivo, no_publicado, reintentos, duplicados = db.execute(
            "SELECT * FROM resumen").fetchone()
        semanas = db.execute("SELECT inicio, dias_esperados, a_tiempo, sla_pct FROM semanal ORDER BY inicio").fetchall()
        if total != a_tiempo + tarde + sin_archivo + no_publicado or sum(r[1] for r in semanas) != total:
            raise ValueError("No reconcilian los estados por día y semana.")
    peor = min(semanas, key=lambda r: (r[3], r[0]))
    peor_inicio = date.fromisoformat(peor[0]).strftime("%d/%m")
    peor_pct = f"{peor[3]:.1f}".removesuffix(".0").replace(".", ",")
    sla = f"{100 * a_tiempo / total:.1f}".removesuffix(".0").replace(".", ",")
    return {
        "eyebrow": "05 / CALIDAD",
        "title": "¿Está el tablero listo a las 08:00?",
        "subtitle": "Puntualidad y excepciones | 07/09 a 02/10/2026",
        "source": "Datos sintéticos · 20 entregas laborables esperadas · horario local",
        "kpis": [["Cumplimiento", f"{sla} %", f"{a_tiempo} de {total} entregas a tiempo"],
                 ["No publicados", str(sin_archivo+no_publicado), f"{sin_archivo} sin archivo y {no_publicado} no publicado"],
                 ["Duplicados bloqueados", str(duplicados), "Reenvíos retenidos en la simulación"]],
        "charts": [
            {"kind": "line", "title": "Cumplimiento por semana",
             "labels": [date.fromisoformat(r[0]).strftime("%d/%m") for r in semanas],
             "values": [r[3] for r in semanas], "unit": "%"},
            {"kind": "bar", "title": "Días fuera del compromiso",
             "labels": ["Tarde", "Sin archivo", "No publicado"],
             "values": [tarde, sin_archivo, no_publicado], "unit": "días"}
        ],
        "insight": f"La semana del {peor_inicio} tuvo {peor_pct} % de cumplimiento. Un día sin archivo no genera una corrida: necesita una alarma aparte."
    }

if __name__ == "__main__":
    model = analizar()
    (ROOT / "dashboard.json").write_text(json.dumps(model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Calidad: controles OK; dashboard.json regenerado.")
