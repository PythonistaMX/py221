"""Paso 5: OAuth 2.0 con flujo de contraseña y la API protegida."""

import pytest
from conftest import CONTRASENA_PERSONAL


def pedir_token(cliente, **datos):
    """Envía el formulario de ``/api/token`` con los datos dados."""
    return cliente.post("/api/token", data=datos)


def test_pedir_token_con_credenciales_correctas_devuelve_token_bearer(cliente, personal):
    # Ejecutar
    respuesta = pedir_token(
        cliente, grant_type="password", username="beto", password=CONTRASENA_PERSONAL
    )

    # Verificar
    cuerpo = respuesta.get_json()
    assert respuesta.status_code == 200
    assert (cuerpo["token_type"], cuerpo["expires_in"], cuerpo["scope"]) == (
        "Bearer",
        900,
        "catalogo:editar",
    )


@pytest.mark.parametrize(
    ("datos", "error"),
    [
        ({"grant_type": "password", "username": "beto", "password": "equivocada"}, "invalid_grant"),
        ({"grant_type": "password", "username": "beto"}, "invalid_request"),
        ({"grant_type": "client_credentials"}, "unsupported_grant_type"),
    ],
    ids=["contrasena-incorrecta", "falta-password", "flujo-no-admitido"],
)
def test_pedir_token_con_datos_malos_devuelve_400_con_error_oauth(cliente, personal, datos, error):
    respuesta = pedir_token(cliente, **datos)

    assert respuesta.status_code == 400
    assert respuesta.get_json()["error"] == error


def test_operacion_protegida_sin_token_devuelve_401_con_www_authenticate(cliente, refaccion):
    # Ejecutar
    respuesta = cliente.patch(f"/api/productos/{refaccion.id}", json={"existencias": 1})

    # Verificar
    assert respuesta.status_code == 401
    assert respuesta.headers["WWW-Authenticate"] == 'Bearer error="invalid_token"'


@pytest.mark.parametrize(
    "encabezado",
    ["Bearer token-inventado", "Basic dXN1YXJpbzpjbGF2ZQ==", "Bearer "],
    ids=["token-mal-formado", "otro-esquema", "bearer-vacio"],
)
def test_operacion_protegida_con_credencial_invalida_devuelve_401(cliente, refaccion, encabezado):
    respuesta = cliente.patch(
        f"/api/productos/{refaccion.id}",
        json={"existencias": 1},
        headers={"Authorization": encabezado},
    )

    assert respuesta.status_code == 401


def test_token_de_usuario_desactivado_devuelve_401(
    cliente, refaccion, personal, encabezado_personal
):
    # Preparar: el token se emitió antes de desactivar al usuario
    personal.activo = False

    # Ejecutar
    respuesta = cliente.patch(
        f"/api/productos/{refaccion.id}", json={"existencias": 1}, headers=encabezado_personal
    )

    # Verificar
    assert respuesta.get_json()["error_description"] == "El usuario ya no está activo."


def test_token_valido_sin_el_ambito_devuelve_403_insufficient_scope(
    cliente, refaccion, encabezado_personal
):
    # Ejecutar: personal intenta descontinuar (solo admin)
    respuesta = cliente.delete(f"/api/productos/{refaccion.id}", headers=encabezado_personal)

    # Verificar
    assert respuesta.status_code == 403
    assert respuesta.get_json()["error"] == "insufficient_scope"
