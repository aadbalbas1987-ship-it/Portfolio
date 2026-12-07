"""Regresiones con la muestra sintética; no reescribe dashboard.json."""
import io
import json
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import patch

import reproducir

DIR = Path(__file__).resolve().parent
INPUT = DIR / "cartera.csv"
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


    def test_noncanonical_and_missing_dates_rejected_before_sql(self):
        for invalid in ("20260831", "2026-W36-1", "", "2026-08-99"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                dashboard(DATA.replace("2026-08-29", invalid, 1))

    def test_blank_invoice_is_rejected_even_if_totals_unchanged(self):
        with self.assertRaisesRegex(ValueError, "obligatorias"):
            dashboard(DATA.replace("F001,A,", ",A,", 1))

    def test_negative_and_excess_collections_rejected(self):
        for invalid in ("-1,40000", "290000,290001"):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "Importe"):
                dashboard(DATA.replace("290000,40000", invalid, 1))

    def test_chart_reconciles_when_new_cartera_exists(self):
        payload = dashboard(DATA.replace("F006,B,", "F006,E,", 1))
        chart = payload["charts"][1]
        self.assertIn("Cartera E", chart["labels"])
        self.assertEqual(chart["values"][chart["labels"].index("Cartera E")], 150)
        self.assertEqual(sum(chart["values"]), 475)


if __name__ == "__main__":
    unittest.main()
