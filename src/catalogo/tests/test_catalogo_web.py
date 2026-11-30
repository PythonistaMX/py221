"""Páginas web del catálogo: lectura pública, edición y descontinuar por rol."""

import pytest
from catalogo.extensiones import db
from catalogo.productos.modelo import Producto


def test_catalogo_publico_muestra_la_refaccion(cliente, refaccion):
    # Ejecutar
    respuesta = cliente.get("/")

    # Verificar
    assert "Pastillas de freno de disco" in respuesta.get_data(as_text=True)


def test_ficha_de_refaccion_inexistente_devuelve_404(cliente):
    assert cliente.get("/productos/999").status_code == 404


@pytest.mark.parametrize(
    "navegador", ["navegador_personal", "navegador_admin"], ids=["personal", "admin"]
)
def test_personal_y_admin_editan_existencias(request, refaccion, navegador):
    # Preparar
    cliente = request.getfixturevalue(navegador)

    # Ejecutar
    cliente.post(f"/productos/{refaccion.id}/editar", data={"precio": "200.00", "existencias": "5"})

    # Verificar
    assert db.session.get(Producto, refaccion.id).existencias == 5


def test_editar_con_existencias_negativas_muestra_el_error(navegador_personal, refaccion):
    respuesta = navegador_personal.post(
        f"/productos/{refaccion.id}/editar", data={"precio": "200.00", "existencias": "-1"}
    )

    assert "Debe ser 0 o mayor." in respuesta.get_data(as_text=True)


def test_personal_que_intenta_descontinuar_recibe_403(navegador_personal, refaccion):
    # Ejecutar: autenticado, pero sin el rol admin
    respuesta = navegador_personal.post(f"/productos/{refaccion.id}/descontinuar")

    # Verificar
    assert respuesta.status_code == 403
    assert db.session.get(Producto, refaccion.id).estado == "disponible"


def test_anonimo_que_intenta_descontinuar_va_a_iniciar_sesion(cliente, refaccion):
    respuesta = cliente.post(f"/productos/{refaccion.id}/descontinuar")

    assert respuesta.headers["Location"].startswith("/iniciar-sesion")


def test_admin_descontinua_la_refaccion(navegador_admin, refaccion):
    navegador_admin.post(f"/productos/{refaccion.id}/descontinuar")

    assert db.session.get(Producto, refaccion.id).estado == "descontinuado"


def test_admin_da_de_alta_refaccion_desde_el_formulario(navegador_admin):
    navegador_admin.post(
        "/productos/nuevo",
        data={
            "identificador": "RUE-001",
            "nombre": "Cámara de aire",
            "categoria": "ruedas",
            "precio": "95.00",
            "existencias": "40",
        },
    )

    assert db.session.scalar(db.select(Producto.nombre)) == "Cámara de aire"


@pytest.mark.parametrize(
    "ruta", ["/productos/nuevo", "/usuarios/"], ids=["alta-refaccion", "usuarios"]
)
def test_personal_no_entra_a_paginas_de_admin(navegador_personal, ruta):
    assert navegador_personal.get(ruta).status_code == 403


def test_admin_da_de_alta_usuario_desde_el_formulario(navegador_admin):
    respuesta = navegador_admin.post(
        "/usuarios/",
        data={
            "nombre_usuario": "carla",
            "contrasena": "contrasena-de-prueba-carla",
            "rol": "personal",
        },
        follow_redirects=True,
    )

    assert "carla (personal)" in respuesta.get_data(as_text=True)


def test_alta_de_usuario_con_contrasena_corta_muestra_el_error(navegador_admin):
    respuesta = navegador_admin.post(
        "/usuarios/", data={"nombre_usuario": "carla", "contrasena": "corta", "rol": "personal"}
    )

    assert "al menos 12 caracteres" in respuesta.get_data(as_text=True)


def test_editar_con_precio_cero_muestra_el_error(navegador_personal, refaccion):
    respuesta = navegador_personal.post(
        f"/productos/{refaccion.id}/editar", data={"precio": "0", "existencias": "5"}
    )

    assert "El precio debe ser mayor que cero." in respuesta.get_data(as_text=True)
