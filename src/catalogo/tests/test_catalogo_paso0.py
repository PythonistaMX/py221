"""Paso 0: autenticar («¿quién eres?») frente a autorizar («¿puedes?»)."""

import pytest


def test_consultar_catalogo_sin_identidad_devuelve_200(cliente):
    # Ejecutar
    respuesta = cliente.get("/paso0/catalogo")

    # Verificar
    assert respuesta.status_code == 200


@pytest.mark.parametrize(
    ("encabezados", "estado_esperado"),
    [
        ({}, 401),
        ({"X-Usuario-Demo": "desconocido"}, 401),
        ({"X-Usuario-Demo": "beto"}, 403),
        ({"X-Usuario-Demo": "ana"}, 200),
    ],
    ids=["sin-identidad-401", "identidad-desconocida-401", "personal-403", "admin-200"],
)
def test_descontinuar_responde_segun_identidad_y_rol(cliente, encabezados, estado_esperado):
    # Ejecutar
    respuesta = cliente.post("/paso0/descontinuar", headers=encabezados)

    # Verificar
    assert respuesta.status_code == estado_esperado


def test_descontinuar_como_personal_explica_que_falta_el_rol(cliente):
    respuesta = cliente.post("/paso0/descontinuar", headers={"X-Usuario-Demo": "beto"})

    assert respuesta.get_json() == {"error": "No autorizado: beto no tiene el rol admin."}


def test_descontinuar_sin_identidad_pide_iniciar_sesion(cliente):
    respuesta = cliente.post("/paso0/descontinuar")

    assert respuesta.get_json() == {"error": "Necesitas iniciar sesión."}
