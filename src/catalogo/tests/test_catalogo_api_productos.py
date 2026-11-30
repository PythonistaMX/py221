"""API del catálogo con MethodView: consultar, alta, edición y descontinuar."""

import pytest

NUEVA = {
    "identificador": "TRA-001",
    "nombre": "Cadena de 11 velocidades",
    "categoria": "transmision",
    "precio": "420.00",
    "existencias": 12,
}


def test_listar_catalogo_sin_token_devuelve_las_refacciones(cliente, refaccion):
    # Ejecutar
    respuesta = cliente.get("/api/productos")

    # Verificar
    assert [p["identificador"] for p in respuesta.get_json()] == ["FRE-001"]


def test_listar_por_categoria_filtra(cliente, refaccion):
    respuesta = cliente.get("/api/productos?categoria=ruedas")

    assert respuesta.get_json() == []


def test_listar_con_estado_desconocido_devuelve_400(cliente):
    respuesta = cliente.get("/api/productos?estado=perdido")

    assert respuesta.get_json() == {"error": "Estado desconocido: perdido."}


def test_consultar_refaccion_devuelve_precio_como_texto(cliente, refaccion):
    respuesta = cliente.get(f"/api/productos/{refaccion.id}")

    assert respuesta.get_json()["precio"] == "189.00"


def test_consultar_refaccion_inexistente_devuelve_404_en_json(cliente):
    respuesta = cliente.get("/api/productos/999")

    assert respuesta.status_code == 404
    assert respuesta.get_json() == {"error": "No existe la refacción 999."}


def test_alta_como_admin_devuelve_201_y_location(cliente, encabezado_admin):
    # Ejecutar
    respuesta = cliente.post("/api/productos", json=NUEVA, headers=encabezado_admin)

    # Verificar
    assert respuesta.status_code == 201
    assert respuesta.headers["Location"] == f"/api/productos/{respuesta.get_json()['id']}"


def test_alta_como_personal_devuelve_403(cliente, encabezado_personal):
    respuesta = cliente.post("/api/productos", json=NUEVA, headers=encabezado_personal)

    assert respuesta.status_code == 403


@pytest.mark.parametrize(
    ("cambios", "mensaje"),
    [
        ({"precio": "barato"}, "El precio debe ser un número, por ejemplo 249.90."),
        ({"precio": -1}, "El precio debe ser mayor que cero."),
        ({"precio": "0.00"}, "El precio debe ser mayor que cero."),
        (
            {"categoria": "llantas"},
            "Categoría desconocida: llantas. Usa una de: frenos, transmision, ruedas, iluminacion.",
        ),
        ({"existencias": 2.5}, "Las existencias deben ser un número entero."),
        ({"existencias": -3}, "Las existencias no pueden ser negativas."),
        ({"identificador": "X"}, "Faltan campos: nombre, categoria, precio, existencias."),
    ],
    ids=[
        "precio-texto",
        "precio-negativo",
        "precio-cero",
        "categoria-desconocida",
        "existencias-decimal",
        "existencias-negativas",
        "faltan-campos",
    ],
)
def test_alta_con_datos_invalidos_devuelve_400_con_motivo(
    cliente, encabezado_admin, cambios, mensaje
):
    # Preparar
    datos = {"identificador": "X"} if "identificador" in cambios else {**NUEVA, **cambios}

    # Ejecutar
    respuesta = cliente.post("/api/productos", json=datos, headers=encabezado_admin)

    # Verificar
    assert (respuesta.status_code, respuesta.get_json()["error"]) == (400, mensaje)


def test_alta_con_identificador_repetido_devuelve_400(cliente, refaccion, encabezado_admin):
    respuesta = cliente.post(
        "/api/productos", json={**NUEVA, "identificador": "FRE-001"}, headers=encabezado_admin
    )

    assert respuesta.get_json() == {"error": "Ya existe el identificador FRE-001."}


def test_alta_con_cuerpo_que_no_es_json_devuelve_400(cliente, encabezado_admin):
    respuesta = cliente.post("/api/productos", data="hola", headers=encabezado_admin)

    assert respuesta.get_json() == {"error": "El cuerpo debe ser un objeto JSON."}


def test_personal_edita_precio_y_existencias(cliente, refaccion, encabezado_personal):
    # Ejecutar
    respuesta = cliente.patch(
        f"/api/productos/{refaccion.id}",
        json={"precio": "199.90", "existencias": 30},
        headers=encabezado_personal,
    )

    # Verificar
    cuerpo = respuesta.get_json()
    assert (cuerpo["precio"], cuerpo["existencias"]) == ("199.90", 30)


def test_personal_no_puede_editar_otros_campos(cliente, refaccion, encabezado_personal):
    respuesta = cliente.patch(
        f"/api/productos/{refaccion.id}",
        json={"estado": "descontinuado"},
        headers=encabezado_personal,
    )

    assert respuesta.get_json() == {
        "error": "Solo se pueden editar precio y existencias; sobran: estado."
    }


def test_admin_descontinua_y_la_refaccion_sigue_en_el_catalogo(
    cliente, refaccion, encabezado_admin
):
    # Ejecutar
    cliente.delete(f"/api/productos/{refaccion.id}", headers=encabezado_admin)

    # Verificar
    assert cliente.get(f"/api/productos/{refaccion.id}").get_json()["estado"] == "descontinuado"


def test_refaccion_descontinuada_ya_no_se_edita(cliente, refaccion, encabezado_admin):
    cliente.delete(f"/api/productos/{refaccion.id}", headers=encabezado_admin)

    respuesta = cliente.patch(
        f"/api/productos/{refaccion.id}", json={"existencias": 1}, headers=encabezado_admin
    )

    assert respuesta.get_json() == {"error": "La refacción está descontinuada y ya no se edita."}


def test_listar_con_categoria_desconocida_devuelve_400(cliente):
    respuesta = cliente.get("/api/productos?categoria=llantas")

    assert respuesta.status_code == 400


@pytest.mark.parametrize(
    ("existencias", "estado_esperado"),
    [(0, "agotado"), (12, "disponible")],
    ids=["sin-existencias-agotado", "con-existencias-disponible"],
)
def test_alta_calcula_el_estado_segun_existencias(
    cliente, encabezado_admin, existencias, estado_esperado
):
    # Ejecutar
    respuesta = cliente.post(
        "/api/productos", json={**NUEVA, "existencias": existencias}, headers=encabezado_admin
    )

    # Verificar
    assert respuesta.get_json()["estado"] == estado_esperado


def test_dejar_existencias_en_cero_marca_agotado(cliente, refaccion, encabezado_personal):
    respuesta = cliente.patch(
        f"/api/productos/{refaccion.id}", json={"existencias": 0}, headers=encabezado_personal
    )

    assert respuesta.get_json()["estado"] == "agotado"


def test_reponer_existencias_vuelve_a_disponible(cliente, refaccion, encabezado_personal):
    # Preparar
    cliente.patch(
        f"/api/productos/{refaccion.id}", json={"existencias": 0}, headers=encabezado_personal
    )

    # Ejecutar
    respuesta = cliente.patch(
        f"/api/productos/{refaccion.id}", json={"existencias": 5}, headers=encabezado_personal
    )

    # Verificar
    assert respuesta.get_json()["estado"] == "disponible"


def test_listar_por_estado_agotado_filtra(cliente, refaccion, encabezado_personal):
    cliente.patch(
        f"/api/productos/{refaccion.id}", json={"existencias": 0}, headers=encabezado_personal
    )

    respuesta = cliente.get("/api/productos?estado=agotado")

    assert [p["identificador"] for p in respuesta.get_json()] == ["FRE-001"]
