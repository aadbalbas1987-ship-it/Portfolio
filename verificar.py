"""Verificación de la edición del portfolio (sin cambios en un servidor)."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = ROOT / "portfolio-casos"
BASE = ROOT / "retail-analytics-portfolio"


def run(*args, cwd=ROOT):
    subprocess.run([sys.executable, *map(str, args)], cwd=cwd, check=True)


def diagnose_links():
    for doc in ROOT.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            if "://" in link or link.startswith("#"):
                continue
            destination = (doc.parent / link.split("#", 1)[0]).resolve()
            if not destination.is_relative_to(ROOT) or not destination.exists():
                raise ValueError(f"{doc.relative_to(ROOT)}: enlace local roto: {link}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--retail-db", type=Path, help="SQLite generado por el pipeline base")
    p.add_argument("--render", action="store_true", help="Regenera los PNG y PDF (Pillow y ReportLab)")
    args = p.parse_args()
    diagnose_links()
    run("-m", "unittest", "discover", "-s", "tests", "-v", cwd=BASE)
    for folder in sorted(CASES.glob("0[2-5]-*")):
        run("reproducir.py", cwd=folder)
        if (folder / "test_caso.py").is_file():
            run("-m", "unittest", "discover", "-s", ".", "-p", "test_caso.py", "-v", cwd=folder)
    if args.retail_db:
        run("reproducir.py", args.retail_db.resolve(), cwd=CASES / "01-retail")
    else:
        print("Caso 01: no se regeneró; no se pasó --retail-db.")
    for folder in sorted(CASES.glob("0[1-5]-*")):
        metrics = json.loads((folder / "dashboard.json").read_text(encoding="utf-8"))
        if len(metrics["kpis"]) != 3 or len(metrics["charts"]) != 2:
            raise ValueError(f"{folder.name}: estructura de tablero inesperada")
        for metric in metrics["charts"]:
            if not len(metric["labels"]) == len(metric["values"]) > 0:
                raise ValueError(f"{folder.name}: datos incompletos en el tablero")
    if args.render:
        run("render.py", cwd=CASES)
        run("build_pdfs.py", cwd=CASES)
    print("Enlaces, pruebas y estructura de tableros verificados.")


if __name__ == "__main__":
    main()
