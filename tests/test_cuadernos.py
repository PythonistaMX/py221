"""Valida la estructura de los cuadernos con nbformat, sin ejecutarlos."""

from pathlib import Path

import nbformat
import pytest

REPOSITORIO = Path(__file__).resolve().parents[1]
CUADERNOS = sorted(REPOSITORIO.glob("[0-9][0-9]_*.ipynb")) + sorted(
    REPOSITORIO.glob("*bis*.ipynb")
)
# Unique, stable order
CUADERNOS = sorted(set(CUADERNOS))


def test_hay_cuadernos():
    assert CUADERNOS, "No se encontraron cuadernos de lección."


@pytest.mark.parametrize("ruta", CUADERNOS, ids=lambda p: p.name)
def test_cuaderno_valido(ruta):
    nb = nbformat.read(ruta, as_version=4)
    nbformat.validate(nb)
