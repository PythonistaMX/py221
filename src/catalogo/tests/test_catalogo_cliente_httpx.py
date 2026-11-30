"""Cliente httpx de la API: sin red, con ``MockTransport`` o con la propia app.

``httpx.MockTransport`` recibe una función que contesta cada petición: así
se prueba el cliente sin servidor. ``httpx.WSGITransport`` conecta el
cliente directamente con la aplicación Flask, también sin red.
"""

import httpx
import pytest
from catalogo.cliente import ClienteCatalogo, ErrorDelCatalogo
from conftest import CONTRASENA_PERSONAL


def responder_token(peticion: httpx.Request) -> httpx.Response:
    """Servidor simulado: solo conoce ``POST /api/token``."""
    if peticion.url.path == "/api/token":
        return httpx.Response(200, json={"access_token": "token-simulado", "token_type": "Bearer"})
    return httpx.Response(404, json={"error": "No existe."})


def test_iniciar_sesion_envia_formulario_oauth_y_guarda_el_token():
    # Preparar
    peticiones = []

    def servidor(peticion):
        peticiones.append(peticion)
        return responder_token(peticion)

    cliente = ClienteCatalogo(
        httpx.Client(transport=httpx.MockTransport(servidor), base_url="http://catalogo")
    )

    # Ejecutar
    cliente.iniciar_sesion("beto", "contrasena-simulada")

    # Verificar
    assert cliente.token == "token-simulado"
    assert b"grant_type=password" in peticiones[0].content


def test_actualizar_existencias_envia_authorization_bearer():
    # Preparar
    recibidos = {}

    def servidor(peticion):
        recibidos["autorizacion"] = peticion.headers.get("Authorization")
        return httpx.Response(200, json={"id": 1, "existencias": 3})

    cliente = ClienteCatalogo(
        httpx.Client(transport=httpx.MockTransport(servidor), base_url="http://catalogo")
    )
    cliente.token = "token-simulado"

    # Ejecutar
    cliente.actualizar_existencias(1, 3)

    # Verificar
    assert recibidos["autorizacion"] == "Bearer token-simulado"


@pytest.mark.parametrize(
    ("estado", "cuerpo", "mensaje"),
    [
        (
            400,
            {"error": "invalid_grant", "error_description": "Usuario o contraseña incorrectos."},
            "400: Usuario o contraseña incorrectos.",
        ),
        (
            401,
            {
                "error": "invalid_token",
                "error_description": "El token de acceso venció; pide uno nuevo.",
            },
            "401: El token de acceso venció; pide uno nuevo.",
        ),
    ],
    ids=["contrasena-incorrecta", "token-vencido"],
)
def test_errores_de_la_api_se_convierten_en_error_del_catalogo(estado, cuerpo, mensaje):
    transporte = httpx.MockTransport(lambda peticion: httpx.Response(estado, json=cuerpo))
    cliente = ClienteCatalogo(httpx.Client(transport=transporte, base_url="http://catalogo"))

    with pytest.raises(ErrorDelCatalogo, match=mensaje):
        cliente.iniciar_sesion("beto", "contrasena-simulada")


def test_cliente_contra_la_app_real_sin_red(app, refaccion, personal):
    # Preparar: el transporte WSGI llama a la app Flask en el mismo proceso
    http = httpx.Client(transport=httpx.WSGITransport(app=app), base_url="http://catalogo")
    cliente = ClienteCatalogo(http)
    cliente.iniciar_sesion("beto", CONTRASENA_PERSONAL)

    # Ejecutar
    actualizada = cliente.actualizar_existencias(refaccion.id, 7)

    # Verificar
    assert actualizada["existencias"] == 7


def test_cliente_sin_token_recibe_401_de_la_app_real(app, refaccion):
    http = httpx.Client(transport=httpx.WSGITransport(app=app), base_url="http://catalogo")

    with pytest.raises(ErrorDelCatalogo, match="401: Falta el token de acceso."):
        ClienteCatalogo(http).actualizar_existencias(refaccion.id, 7)
