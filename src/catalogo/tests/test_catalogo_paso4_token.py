"""Paso 4: emitir y verificar un token de acceso JWT (JSON Web Token)."""

from datetime import UTC, datetime, timedelta

import jwt
import pytest
from catalogo.autenticacion.paso4_token_de_acceso import (
    TokenInvalido,
    emitir_token,
    emitir_token_para,
    verificar_token,
)

CLAVE = "clave-de-prueba-de-al-menos-32-bytes"
EMISOR = "catalogo-pruebas"


@pytest.fixture
def token_vigente():
    """Token de acceso recién emitido que vence en 15 minutos."""
    return emitir_token(
        "7", ["catalogo:editar"], clave=CLAVE, emisor=EMISOR, duracion=timedelta(minutes=15)
    )


def test_verificar_token_vigente_devuelve_sujeto_y_ambitos(token_vigente):
    # Ejecutar
    carga = verificar_token(token_vigente, clave=CLAVE, emisor=EMISOR)

    # Verificar
    assert (carga["sub"], carga["scope"]) == ("7", "catalogo:editar")


def test_la_carga_util_se_lee_sin_clave_por_eso_no_lleva_secretos(token_vigente):
    # Ejecutar: cualquiera puede leerla, sin verificar la firma
    carga = jwt.decode(token_vigente, options={"verify_signature": False})

    # Verificar
    assert carga["sub"] == "7"


def test_verificar_token_vencido_lanza_error_claro():
    # Preparar: emitido hace una hora, duraba 15 minutos
    hace_una_hora = datetime.now(UTC) - timedelta(hours=1)
    token = emitir_token(
        "7", [], clave=CLAVE, emisor=EMISOR, duracion=timedelta(minutes=15), ahora=hace_una_hora
    )

    # Ejecutar y verificar
    with pytest.raises(TokenInvalido, match="venció"):
        verificar_token(token, clave=CLAVE, emisor=EMISOR)


def test_verificar_token_firmado_con_otra_clave_lanza_firma_invalida(token_vigente):
    with pytest.raises(TokenInvalido, match="firma"):
        verificar_token(token_vigente, clave="otra-clave-de-al-menos-32-bytes!!", emisor=EMISOR)


def test_verificar_token_con_carga_alterada_lanza_firma_invalida(token_vigente):
    # Preparar: se cambia la carga útil y se conserva la firma original
    encabezado, _, firma = token_vigente.split(".")
    carga_falsa = jwt.encode({"sub": "1", "scope": "usuarios:administrar"}, "x" * 32).split(".")[1]
    token_alterado = f"{encabezado}.{carga_falsa}.{firma}"

    # Ejecutar y verificar
    with pytest.raises(TokenInvalido, match="firma"):
        verificar_token(token_alterado, clave=CLAVE, emisor=EMISOR)


def test_verificar_token_de_otro_emisor_lanza_error(token_vigente):
    with pytest.raises(TokenInvalido, match="otro servidor"):
        verificar_token(token_vigente, clave=CLAVE, emisor="otro-emisor")


def test_verificar_texto_que_no_es_token_lanza_mal_formado():
    with pytest.raises(TokenInvalido, match="mal formado"):
        verificar_token("esto-no-es-un-token", clave=CLAVE, emisor=EMISOR)


def test_verificar_token_sin_firma_alg_none_se_rechaza(token_vigente):
    # Preparar: token con «alg: none», es decir, sin firma
    carga = jwt.decode(token_vigente, options={"verify_signature": False})
    sin_firma = jwt.encode(carga, None, algorithm="none")

    # Ejecutar y verificar
    with pytest.raises(TokenInvalido):
        verificar_token(sin_firma, clave=CLAVE, emisor=EMISOR)


def test_emitir_token_sin_clave_lanza_error():
    with pytest.raises(ValueError, match="Falta la clave"):
        emitir_token("7", [], clave="", emisor=EMISOR, duracion=timedelta(minutes=1))


@pytest.mark.parametrize(
    ("rol_fixture", "ambitos_esperados"),
    [
        ("personal", "catalogo:editar"),
        ("admin", "catalogo:editar catalogo:administrar usuarios:administrar"),
    ],
    ids=["personal", "admin"],
)
def test_emitir_token_para_usuario_usa_los_ambitos_de_su_rol(
    app, request, rol_fixture, ambitos_esperados
):
    # Preparar
    usuario = request.getfixturevalue(rol_fixture)

    # Ejecutar
    token = emitir_token_para(usuario)

    # Verificar
    carga = jwt.decode(token, options={"verify_signature": False})
    assert carga["scope"] == ambitos_esperados


def test_emitir_token_para_nunca_da_mas_ambitos_que_el_rol(personal):
    token = emitir_token_para(personal, ["catalogo:editar", "usuarios:administrar"])

    carga = jwt.decode(token, options={"verify_signature": False})
    assert carga["scope"] == "catalogo:editar"
