"""Controles reproducibles del caso de inventario."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from reproducir import ROOT, analizar

HEADERS = "sku,categoria,stock_fisico,reservado,unidades_28d,costo_ars\n"

class InventarioTest(unittest.TestCase):
    def evaluar(self, filas):
        with tempfile.TemporaryDirectory() as carpeta:
            path = Path(carpeta) / "fixture.csv"
            path.write_text(HEADERS + "\n".join(filas) + "\n", encoding="utf-8")
            return analizar(path)

    def test_evidencia_del_portafolio_reconcilia(self):
        dato = analizar()
        self.assertEqual(dato, json.loads((ROOT / "dashboard.json").read_text(encoding="utf-8")))
        self.assertEqual([r[1] for r in dato["kpis"]], ["5", "2", "ARS 221.000"])
        self.assertEqual(sum(dato["charts"][0]["values"]), 5)
        self.assertEqual(sum(dato["charts"][1]["values"]), 221)

    def test_cero_y_borde_de_la_cobertura(self):
        dato = self.evaluar(["A,Uno,0,0,1,10", "B,Uno,0,0,0,10", "C,Dos,1,0,4,30",
                             "D,Dos,1,0,5,30", "E,Tres,3,0,0,40"])
        self.assertEqual([r[1] for r in dato["kpis"]], ["2", "1", "ARS 120"])
        self.assertEqual(dato["charts"][1]["labels"], ["Tres"])
        self.assertIn("revisar Tres", dato["insight"])

    def test_reservas_mayores_al_stock_y_negativos_se_rechazan(self):
        for fila in ("A,Uno,2,3,1,10", "A,Uno,-1,0,1,10", "A,Uno,2,-1,1,10",
                     "A,Uno,2,0,-1,10", "A,Uno,2,0,1,-10", "A, ,2,0,1,10"):
            with self.subTest(fila=fila), self.assertRaises(sqlite3.IntegrityError):
                self.evaluar([fila])

    def test_no_coacciona_unidades_fraccionarias(self):
        for fila in ("A,Uno,1.5,0,1,10", "A,Uno,2,0.5,1,10", "A,Uno,2,0,1.5,10"):
            with self.subTest(fila=fila), self.assertRaises(ValueError):
                self.evaluar([fila])

if __name__ == "__main__":
    unittest.main()
