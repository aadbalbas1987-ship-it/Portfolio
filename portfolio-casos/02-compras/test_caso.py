"""Regresiones con la muestra sintética; no reescribe dashboard.json."""
import io
import json
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import patch

import reproducir

DIR = Path(__file__).resolve().parent
INPUT = DIR / "compras.csv"
DATA = INPUT.read_text(encoding="utf-8")


def dashboard(text=DATA):
    """Sustituye solo el CSV en memoria y captura el JSON sin escribir."""
    old_open = Path.open
    captured = []
    def open_fixture(path, *args, **kwargs):
        if path == INPUT:
            return io.StringIO(text)
        return old_open(path, *args, **kwargs)
    with patch.object(Path, "open", open_fixture), patch.object(Path, "write_text", lambda _, body, **kwargs: captured.append(body)):
        with patch("builtins.print"):
            reproducir.main()
    return json.loads(captured[0])


class Regressions(unittest.TestCase):
    def test_original_dashboard(self):
        self.assertEqual(dashboard(), json.loads((DIR / "dashboard.json").read_text(encoding="utf-8")))

    def test_duplicate_id(self):
        duplicate = DATA.splitlines()[1]
        with self.assertRaisesRegex(sqlite3.IntegrityError, "UNIQUE"):
            dashboard(DATA + duplicate + "\n")


    def test_noncanonical_dates_rejected_before_sql(self):
        for invalid in ("20261005", "2026-W41-1", "2026-10-35"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                dashboard(DATA.replace("2026-10-05", invalid, 1))

    def test_missing_required_date(self):
        with self.assertRaises(ValueError):
            dashboard(DATA.replace("OC01-01,Proveedor A,Insumos,2026-10-06,", "OC01-01,Proveedor A,Insumos,,", 1))

    def test_blank_id_and_short_row_fail_even_if_totals_unchanged(self):
        with self.assertRaisesRegex(ValueError, "obligatorios"):
            dashboard(DATA.replace("OC05-01,Proveedor A", ",Proveedor A", 1))
        with self.assertRaisesRegex(ValueError, "cantidad de campos"):
            dashboard(DATA.replace("OC05-01,Proveedor A,Insumos,2026-11-03,", "OC05-01,Proveedor A,Insumos,2026-11-03", 1))

    def test_changed_family_updates_supplier_insight(self):
        payload = dashboard(DATA.replace("OC06-01,Proveedor B,Embalajes", "OC06-01,Proveedor B,Repuestos", 1))
        self.assertIn("Embalajes: 2", payload["insight"])
        self.assertIn("Repuestos: 1", payload["insight"])
        self.assertEqual(sum(payload["charts"][1]["values"]), 6)


if __name__ == "__main__":
    unittest.main()
