"""Paso 3: iniciar sesión con Flask-Login y proteger vistas por rol."""

import pytest
from conftest import CONTRASENA_PERSONAL, iniciar_sesion


def test_iniciar_sesion_correcta_redirige_y_envia_cookie(cliente, personal):
    # Ejecutar
    respuesta = iniciar_sesion(cliente, "beto", CONTRASENA_PERSONAL)

    # Verificar
    assert respuesta.status_code == 302
    assert "session=" in respuesta.headers["Set-Cookie"]


def test_iniciar_sesion_con_contrasena_incorrecta_muestra_mensaje(cliente, personal):
    respuesta = iniciar_sesion(cliente, "beto", "contrasena-equivocada")

    assert respuesta.status_code == 200
    assert "Usuario o contraseña incorrectos." in respuesta.get_data(as_text=True)


def test_vista_protegida_sin_cookie_redirige_a_iniciar_sesion(cliente, refaccion):
    # Ejecutar: cookie ausente, nadie inició sesión
    respuesta = cliente.get(f"/productos/{refaccion.id}/editar")

    # Verificar
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].startswith("/iniciar-sesion")


def test_iniciar_sesion_vuelve_a_la_pagina_pedida(cliente, personal):
    respuesta = cliente.post(
        "/iniciar-sesion?next=/productos/1/editar",
        data={"nombre_usuario": "beto", "contrasena": CONTRASENA_PERSONAL},
    )

    assert respuesta.headers["Location"] == "/productos/1/editar"


@pytest.mark.parametrize(
    "destino",
    ["https://sitio-ajeno.example/", "//sitio-ajeno.example/"],
    ids=["url-absoluta", "url-sin-esquema"],
)
def test_iniciar_sesion_ignora_destinos_de_otro_sitio(cliente, personal, destino):
    respuesta = cliente.post(
        f"/iniciar-sesion?next={destino}",
        data={"nombre_usuario": "beto", "contrasena": CONTRASENA_PERSONAL},
    )

    assert respuesta.headers["Location"] == "/"


def test_cerrar_sesion_quita_el_acceso(navegador_personal, refaccion):
    # Preparar
    navegador_personal.post("/cerrar-sesion")

    # Ejecutar
    respuesta = navegador_personal.get(f"/productos/{refaccion.id}/editar")

    # Verificar
    assert respuesta.status_code == 302


def test_formulario_sin_token_csrf_se_rechaza_con_400(app, personal):
    # Preparar: se enciende la protección CSRF, apagada en las demás pruebas
    app.config["WTF_CSRF_ENABLED"] = True
    cliente = app.test_client()

    # Ejecutar
    respuesta = iniciar_sesion(cliente, "beto", CONTRASENA_PERSONAL)

    # Verificar
    assert respuesta.status_code == 400
