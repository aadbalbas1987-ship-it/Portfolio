from contextlib import closing
import csv
from decimal import Decimal
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from src.pipeline import QualityError, run

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "data/sample_synthetic.csv"


class TestPipeline(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.out = self.temp / "result"

    def test_quality_balance_and_pence(self):
        report = run(FIXTURE, self.out)
        self.assertEqual(8, report["input_rows"])
        self.assertEqual(7, report["accepted_rows"])
        self.assertEqual(1, report["rejected_rows"])
        self.assertEqual(2, report["missing_customer_rows"])
        self.assertEqual(1, report["exact_duplicate_rows"])
        self.assertEqual(1, report["subpenny_price_rows"])
        self.assertEqual({"fecha_invalida": 1}, report["rejections_by_reason"])
        self.assertEqual({"sale": 4, "cancellation": 1, "adjustment": 1, "no_charge": 1},
                         report["rows_by_line_kind"])
        self.assertEqual({"gross_sales_pence": 1301, "cancelled_pence": 250,
                          "net_sales_pence": 1051, "adjustments_pence": -150,
                          "sale_invoices": 2}, report["kpi"])
        self.assertEqual(report, json.loads((self.out / "quality.json").read_text()))
        with (self.out / "sales_lines.csv").open(encoding="utf-8", newline="") as file:
            csv_rows = list(csv.DictReader(file))
        check = next(row for row in csv_rows if row["invoice_id"] == "000103")
        self.assertEqual("34", check["unit_price_pence"])
        self.assertEqual("101", check["line_total_pence"])
        self.assertIsNotNone(next(row for row in csv_rows if row["invoice_id"] == "000101"))
        with closing(sqlite3.connect(self.out / "retail.sqlite")) as db:
            self.assertEqual(("01001",), db.execute(
                "SELECT customer_id FROM sales_lines WHERE invoice_id='000101' LIMIT 1").fetchone())
            for path in (ROOT / "sql").glob("*.sql"):
                with self.subTest(query=path.name):
                    self.assertTrue(db.execute(path.read_text()).fetchall())

    def test_does_not_clobber_existing_bundle(self):
        run(FIXTURE, self.out)
        prior = (self.out / "quality.json").read_bytes()
        with self.assertRaisesRegex(QualityError, "ya existe"):
            run(FIXTURE, self.out)
        self.assertEqual(prior, (self.out / "quality.json").read_bytes())

    def test_fails_closed_on_bad_header(self):
        bad = self.temp / "bad.csv"
        bad.write_text("InvoiceNo,Price\nA,99\n", encoding="utf-8")
        with self.assertRaisesRegex(QualityError, "Columnas obligatorias"):
            run(bad, self.out)
        self.assertFalse(self.out.exists())
        self.assertEqual([], list(self.temp.glob(".retail-stage-*")))

    def test_snapshot_keeps_provenance_if_source_is_replaced(self):
        import hashlib
        from unittest.mock import patch
        import src.pipeline as pipeline
        source = self.temp / "recepcion.csv"
        source.write_bytes(FIXTURE.read_bytes())
        expected = hashlib.sha256(source.read_bytes()).hexdigest()
        original_build = pipeline.build_bundle

        def replace_origin(snapshot, *args, **kwargs):
            self.assertNotEqual(snapshot.resolve(), source.resolve())
            source.write_text("Columnas de otro lote", encoding="utf-8")
            return original_build(snapshot, *args, **kwargs)

        with patch.object(pipeline, "build_bundle", side_effect=replace_origin):
            report = run(source, self.out)
        self.assertEqual("recepcion.csv", report["source"])
        self.assertEqual(expected, report["sha256"])
        self.assertEqual(7, report["accepted_rows"])
        self.assertEqual({"retail.sqlite", "quality.json", "rejected_rows.csv", "sales_lines.csv"},
                         {x.name for x in self.out.iterdir()})

    def test_reject_limit_prevents_publication(self):
        with self.assertRaisesRegex(QualityError, "fuera de tolerancia"):
            run(FIXTURE, self.out, Decimal("0"))
        self.assertFalse(self.out.exists())

    def test_xlsx_and_date_types(self):
        try:
            from openpyxl import Workbook
        except ImportError:
            self.skipTest("openpyxl es opcional para CSV")
        from datetime import datetime
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Online Retail"
        sheet.append(("InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
                      "UnitPrice", "CustomerID", "Country"))
        sheet.append(("012345", "00001", "X", 3, datetime(2011, 3, 7, 10, 30),
                      .335, None, "United Kingdom"))
        file = self.temp / "source.xlsx"
        workbook.save(file)
        workbook.close()
        report = run(file, self.out)
        self.assertEqual(101, report["kpi"]["gross_sales_pence"])


if __name__ == "__main__":
    unittest.main()
