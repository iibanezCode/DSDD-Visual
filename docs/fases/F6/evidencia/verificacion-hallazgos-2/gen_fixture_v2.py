#!/usr/bin/env python3
"""Ejecuta fixtures/build_fixture_f6.py confinando su raíz de scratch a /private/tmp/dsdd-visual-verif/v2.

El generador original impone /private/tmp/dsdd-visual-f6; esta verificación exige
aislar todo producto/estado en /private/tmp/dsdd-visual-verif. No se modifica el
repositorio: se sustituye en memoria la raíz permitida y se ejecuta el mismo código.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[5]
SOURCE = ROOT / "fixtures" / "build_fixture_f6.py"
ALLOWED = "/private/tmp/dsdd-visual-verif/v2"


def main():
    source = SOURCE.read_text()
    old = "allowed=Path('/private/tmp/dsdd-visual-f6').resolve()"
    new = f"allowed=Path('{ALLOWED}').resolve()"
    if old not in source:
        raise SystemExit("no se encontró la raíz de scratch esperada en build_fixture_f6.py")
    sys.argv[0] = str(SOURCE)
    exec(compile(source.replace(old, new), str(SOURCE), "exec"), {"__name__": "__main__", "__file__": str(SOURCE)})


if __name__ == "__main__":
    main()
