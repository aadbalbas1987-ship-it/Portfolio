"""Controles reproducibles del calendario de publicaciones."""
import csv
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from reproducir import ROOT, analizar

class CalidadTest(unittest.TestCase):
    def cambiar(self, original, modificado):
        base = (ROOT / "datos.csv").read_text(encoding="utf-8")
        self.assertIn(original, base)
        with tempfile.TemporaryDirectory() as carpeta:
            path = Path(carpeta) / "fixture.csv"
            path.write_text(base.replace(original, modificado, 1), encoding="utf-8")
            return analizar(path)

    def test_evidencia_del_portafolio_reconcilia(self):
        dato = analizar()
        self.assertEqual(dato, json.loads((ROOT / "dashboard.json").read_text(encoding="utf-8")))
        self.assertEqual([r[1] for r in dato["kpis"]], ["80 %", "2", "4"])
        self.assertEqual(dato["charts"][0]["values"], [80.0, 60.0, 80.0, 100.0])
        self.assertEqual(dato["charts"][1]["values"], [2, 1, 1])

    def test_fecha_esperada_omitida_y_sustitucion_por_sabado(self):
        with self.assertRaisesRegex(ValueError, "faltantes"):
            self.cambiar("2026-09-15,08:00,,,0,0\n", "")
        with self.assertRaisesRegex(ValueError, "2026-09-11.*2026-09-12"):
            self.cambiar("2026-09-11,08:00", "2026-09-12,08:00")
        with self.assertRaisesRegex(ValueError, "duplicadas"):
            self.cambiar("2026-09-11,08:00", "2026-09-10,08:00")

    def test_horarios_inconsistentes(self):
        with self.assertRaisesRegex(ValueError, "08:00"):
            self.cambiar("2026-09-14,08:00", "2026-09-14,09:00")
        with self.assertRaisesRegex(ValueError, "HH:MM"):
            self.cambiar("2026-09-14,08:00,07:42", "2026-09-14,08:00,07:42+00:00")
        with self.assertRaisesRegex(ValueError, "anterior"):
            self.cambiar("2026-09-14,08:00,07:42,07:51", "2026-09-14,08:00,07:42,07:30")

    def test_puntualidad_al_corte_y_reenvio_no_cuentan_como_publicaciones_extra(self):
        al_corte = self.cambiar("2026-09-09,08:00,07:55,08:02", "2026-09-09,08:00,07:55,08:00")
        self.assertEqual(al_corte["kpis"][0][1], "85 %")
        reenvio = self.cambiar("2026-09-15,08:00,,,0,0", "2026-09-15,08:00,,,0,1")
        self.assertEqual([r[1] for r in reenvio["kpis"]], ["80 %", "2", "5"])
        self.assertEqual(reenvio["charts"][1]["values"], [2, 1, 1])

    def test_sql_reintentos_no_cuentan_como_entregas(self):
        with (ROOT / "datos.csv").open(encoding="utf-8", newline="") as archivo:
            filas = [tuple(campo or None for campo in fila) for fila in list(csv.reader(archivo))[1:]]
        with sqlite3.connect(":memory:") as db:
            db.execute("""CREATE TABLE entregas(
                fecha TEXT, corte_local TEXT, recepcion_local TEXT, publicacion_local TEXT,
                intentos INTEGER, duplicados_bloqueados INTEGER
            )""")
            db.executemany("INSERT INTO entregas VALUES (?,?,?,?,?,?)", filas)
            db.executescript((ROOT / "queries.sql").read_text(encoding="utf-8"))
            self.assertEqual(db.execute("SELECT * FROM resumen").fetchone(),
                             (20, 16, 2, 1, 1, 7, 4))

    def test_intentos_o_publicacion_sin_archivo_esperado(self):
        with self.assertRaisesRegex(ValueError, "intentos"):
            self.cambiar("2026-09-15,08:00,,,0,0", "2026-09-15,08:00,,,1,0")
        with self.assertRaisesRegex(ValueError, "sin recepción"):
            self.cambiar("2026-09-15,08:00,,,0,0", "2026-09-15,08:00,,07:51,0,0")

if __name__ == "__main__":
    unittest.main()
