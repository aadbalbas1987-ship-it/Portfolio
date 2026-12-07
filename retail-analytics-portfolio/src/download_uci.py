"""Descarga exclusivamente Online Retail desde el repositorio oficial UCI."""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
EXPECTED = "Online Retail.xlsx"
LIMIT = 32 * 1024 * 1024


def download(destination: Path) -> None:
    if destination.suffix.lower() != ".xlsx" or destination.exists() or destination.is_symlink():
        raise ValueError("Seleccioná una ruta .xlsx nueva.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".uci-", dir=destination.parent) as folder:
        work = Path(folder)
        archive, output = work / "uci.zip", work / EXPECTED
        with urlopen(URL, timeout=75) as response, archive.open("wb") as temp:
            if not response.geturl().startswith("https://archive.ics.uci.edu/"):
                raise ValueError("El archivo redirigió a un dominio inesperado.")
            count = 0
            while chunk := response.read(1024 * 1024):
                count += len(chunk)
                if count > LIMIT:
                    raise ValueError("El ZIP supera el tamaño esperado.")
                temp.write(chunk)
        with ZipFile(archive) as bundle:
            member = bundle.getinfo(EXPECTED)
            if not 4 <= member.file_size <= LIMIT:
                raise ValueError("La planilla no tiene el tamaño esperado.")
            with bundle.open(member) as file, output.open("wb") as target:
                shutil.copyfileobj(file, target)
        with ZipFile(output) as workbook:
            if "xl/workbook.xml" not in workbook.namelist():
                raise ValueError("No se recibió un XLSX válido.")
        # Hard link atómico que no sobrescribe una copia previa.
        destination.hardlink_to(output)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?", default=Path("data/Online Retail.xlsx"))
    args = parser.parse_args(argv)
    try:
        download(args.destination)
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    from .pipeline import digest
    print(f"Descargado: {args.destination}\nSHA-256: {digest(args.destination)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
