"""API de usuarios: solo el rol «admin» la usa."""

import pytest


def test_admin_lista_usuarios_sin_hash(cliente, admin, encabezado_admin):
    # Ejecutar
    respuesta = cliente.get("/api/usuarios", headers=encabezado_admin)

    # Verificar
    assert respuesta.get_json() == [
        {"id": admin.id, "nombre_usuario": "ana", "rol": "admin", "activo": True}
    ]


def test_personal_no_administra_usuarios_403(cliente, encabezado_personal):
    respuesta = cliente.get("/api/usuarios", headers=encabezado_personal)

    assert respuesta.status_code == 403


def test_sin_token_no_administra_usuarios_401(cliente):
    respuesta = cliente.get("/api/usuarios")

    assert respuesta.status_code == 401


def test_admin_da_de_alta_personal(cliente, encabezado_admin):
    respuesta = cliente.post(
        "/api/usuarios",
        json={
            "nombre_usuario": "carla",
            "contrasena": "contrasena-de-prueba-carla",
            "rol": "personal",
        },
        headers=encabezado_admin,
    )

    assert (respuesta.status_code, respuesta.get_json()["rol"]) == (201, "personal")


@pytest.mark.parametrize(
    ("datos", "mensaje"),
    [
        (
            {"nombre_usuario": "carla", "contrasena": "corta", "rol": "personal"},
            "La contraseña debe tener al menos 12 caracteres.",
        ),
        (
            {"nombre_usuario": "carla", "contrasena": "contrasena-larga-1", "rol": "jefe"},
            "Rol desconocido: jefe. Usa personal o admin.",
        ),
        (
            {"nombre_usuario": "ana", "contrasena": "contrasena-larga-1", "rol": "personal"},
            "Ya existe el usuario ana.",
        ),
    ],
    ids=["contrasena-corta", "rol-desconocido", "usuario-repetido"],
)
def test_alta_de_usuario_con_datos_invalidos_devuelve_400(
    cliente, encabezado_admin, datos, mensaje
):
    respuesta = cliente.post("/api/usuarios", json=datos, headers=encabezado_admin)

    assert (respuesta.status_code, respuesta.get_json()["error"]) == (400, mensaje)
