"""Paso 2: se guarda el hash de la contraseña, nunca la contraseña."""

import pytest
from catalogo.autenticacion.paso2_hash import (
    ContrasenaDebil,
    CredencialesInvalidas,
    autenticar,
    generar_hash,
    verificar_contrasena,
)
from conftest import CONTRASENA_PERSONAL


def test_generar_hash_no_contiene_la_contrasena():
    # Ejecutar
    hash_guardado = generar_hash("una-contrasena-larga")

    # Verificar
    assert "una-contrasena-larga" not in hash_guardado


def test_generar_hash_dos_veces_da_hashes_distintos_por_la_sal():
    assert generar_hash("una-contrasena-larga") != generar_hash("una-contrasena-larga")


@pytest.mark.parametrize(
    ("presentada", "esperado"),
    [("una-contrasena-larga", True), ("otra-contrasena-larga", False)],
    ids=["contrasena-correcta", "contrasena-incorrecta"],
)
def test_verificar_contrasena_compara_contra_el_hash(presentada, esperado):
    # Preparar
    hash_guardado = generar_hash("una-contrasena-larga")

    # Ejecutar y verificar
    assert verificar_contrasena(hash_guardado, presentada) is esperado


def test_generar_hash_con_contrasena_corta_lanza_error_claro():
    with pytest.raises(ContrasenaDebil, match="al menos 12 caracteres"):
        generar_hash("corta")


def test_autenticar_con_contrasena_correcta_devuelve_al_usuario(personal):
    assert autenticar("beto", CONTRASENA_PERSONAL) == personal


@pytest.mark.parametrize(
    ("nombre", "contrasena"),
    [("beto", "contrasena-equivocada"), ("nadie", CONTRASENA_PERSONAL)],
    ids=["contrasena-incorrecta", "usuario-inexistente"],
)
def test_autenticar_con_credenciales_malas_da_el_mismo_mensaje(personal, nombre, contrasena):
    with pytest.raises(CredencialesInvalidas, match="Usuario o contraseña incorrectos."):
        autenticar(nombre, contrasena)


def test_autenticar_usuario_desactivado_lanza_error(personal):
    # Preparar
    personal.activo = False

    # Ejecutar y verificar
    with pytest.raises(CredencialesInvalidas):
        autenticar("beto", CONTRASENA_PERSONAL)
