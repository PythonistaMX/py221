"""Las muestras leen la clave de Flask desde el entorno."""

import os
from pathlib import Path

import pytest

REPOSITORIO = Path(__file__).resolve().parents[1]
CFGS = [
    REPOSITORIO / "settings.cfg",
    REPOSITORIO / "src/abc_alumnos/settings.cfg",
    REPOSITORIO / "src/proyecto-blueprint/settings.cfg",
    REPOSITORIO / "src/proyecto-marshmallow/abc_alumnos/settings.cfg",
    REPOSITORIO / "src/estructura-flask/apiflaskdemo/settings.py",
]


@pytest.mark.parametrize("ruta", CFGS, ids=lambda p: str(p.relative_to(REPOSITORIO)))
def test_secret_key_desde_entorno(ruta, monkeypatch):
    monkeypatch.setenv("FLASK_SECRET_KEY", "from-env-test")
    ns: dict = {"__file__": str(ruta)}
    exec(compile(ruta.read_text(encoding="utf-8"), str(ruta), "exec"), ns)
    assert ns["SECRET_KEY"] == "from-env-test"
