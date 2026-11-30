"""Paso 1: la sesión viaja en una cookie firmada."""


def test_primera_visita_envia_set_cookie_httponly(cliente):
    # Ejecutar
    respuesta = cliente.get("/paso1/visitas")

    # Verificar
    assert "HttpOnly" in respuesta.headers["Set-Cookie"]


def test_segunda_visita_con_cookie_recuerda_la_cuenta(cliente):
    # Preparar
    cliente.get("/paso1/visitas")

    # Ejecutar
    respuesta = cliente.get("/paso1/visitas")

    # Verificar
    assert respuesta.get_json() == {"visitas": 2}


def test_visita_sin_cookie_empieza_de_nuevo(cliente):
    # Preparar: el navegador olvida la cookie (cookie ausente)
    cliente.get("/paso1/visitas")
    cliente.delete_cookie("session")

    # Ejecutar
    respuesta = cliente.get("/paso1/visitas")

    # Verificar
    assert respuesta.get_json() == {"visitas": 1}


def test_cookie_alterada_se_descarta_por_su_firma(cliente):
    # Preparar: alguien cambia un carácter de los datos de la cookie
    cliente.get("/paso1/visitas")
    original = cliente.get_cookie("session").value
    nuevo = "A" if original[5] != "A" else "B"
    alterada = original[:5] + nuevo + original[6:]
    cliente.set_cookie("session", alterada)

    # Ejecutar
    respuesta = cliente.get("/paso1/visitas")

    # Verificar
    assert respuesta.get_json() == {"visitas": 1}
