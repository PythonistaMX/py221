"""Pruebas de humo de las bibliotecas del curso."""

import importlib

import pytest

PAQUETES = ["flask", "apiflask", "flask_sqlalchemy", "flask_login", "flask_wtf", "jsonschema"]


@pytest.mark.parametrize("nombre", PAQUETES)
def test_importa_paquete(nombre):
    importlib.import_module(nombre)
