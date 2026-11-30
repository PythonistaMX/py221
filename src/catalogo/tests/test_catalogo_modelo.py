"""Reglas del modelo Producto: precio, existencias, categoría y estado."""

from decimal import Decimal

import pytest
from catalogo.productos.modelo import (
    DatosInvalidos,
    Estado,
    estado_segun_existencias,
    leer_categoria,
    leer_existencias,
    leer_precio,
)


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [("189", Decimal("189.00")), (45.5, Decimal("45.50")), ("0.01", Decimal("0.01"))],
    ids=["texto-entero", "numero-decimal", "un-centavo"],
)
def test_leer_precio_valido_devuelve_decimal_con_dos_decimales(valor, esperado):
    assert leer_precio(valor) == esperado


@pytest.mark.parametrize(
    ("valor", "mensaje"),
    [
        ("0", "El precio debe ser mayor que cero."),
        ("-10", "El precio debe ser mayor que cero."),
        ("0.004", "El precio debe ser mayor que cero."),
        ("barato", "El precio debe ser un número, por ejemplo 249.90."),
        ("NaN", "El precio debe ser un número, por ejemplo 249.90."),
    ],
    ids=["cero", "negativo", "redondea-a-cero", "texto", "no-es-numero"],
)
def test_leer_precio_invalido_lanza_error_claro(valor, mensaje):
    with pytest.raises(DatosInvalidos, match=mensaje):
        leer_precio(valor)


@pytest.mark.parametrize("valor", [0, 7], ids=["cero", "positivo"])
def test_leer_existencias_acepta_enteros_desde_cero(valor):
    assert leer_existencias(valor) == valor


@pytest.mark.parametrize(
    ("valor", "mensaje"),
    [
        (-1, "no pueden ser negativas"),
        ("3", "deben ser un número entero"),
        (True, "deben ser un número entero"),
    ],
    ids=["negativo", "texto", "valor-logico"],
)
def test_leer_existencias_invalidas_lanza_error_claro(valor, mensaje):
    with pytest.raises(DatosInvalidos, match=mensaje):
        leer_existencias(valor)


def test_leer_categoria_desconocida_lista_las_permitidas():
    with pytest.raises(
        DatosInvalidos, match="Usa una de: frenos, transmision, ruedas, iluminacion"
    ):
        leer_categoria("llantas")


@pytest.mark.parametrize(
    ("estado_actual", "existencias", "esperado"),
    [
        (None, 0, Estado.AGOTADO),
        (None, 3, Estado.DISPONIBLE),
        ("disponible", 0, Estado.AGOTADO),
        ("agotado", 4, Estado.DISPONIBLE),
        ("descontinuado", 9, Estado.DESCONTINUADO),
    ],
    ids=[
        "alta-sin-existencias",
        "alta-con-existencias",
        "se-acaban",
        "se-reponen",
        "descontinuado-no-cambia",
    ],
)
def test_estado_segun_existencias(estado_actual, existencias, esperado):
    assert estado_segun_existencias(estado_actual, existencias) == esperado
