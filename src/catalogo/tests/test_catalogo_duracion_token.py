"""Vida del token de acceso configurable con FLASK_JWT_DURACION_SEGUNDOS.

Para ver vencer un token no se espera de verdad: se sustituye la función
que da la hora (``ahora_utc``) para emitir el token «en el pasado».
"""

from datetime import timedelta

import pytest
from catalogo.autenticacion import paso4_token_de_acceso
from catalogo.extensiones import db
from catalogo.usuarios import servicios as usuarios
from conftest import CONTRASENA_PERSONAL

from catalogo import ConfiguracionIncompleta, create_app


def pedir_token_de_beto(cliente):
    """Pide un token de acceso con el flujo de contraseña para «beto»."""
    return cliente.post(
        "/api/token",
        data={"grant_type": "password", "username": "beto", "password": CONTRASENA_PERSONAL},
    )


def test_duracion_por_omision_es_900_segundos(cliente, personal):
    # Ejecutar
    respuesta = pedir_token_de_beto(cliente)

    # Verificar
    assert respuesta.get_json()["expires_in"] == 900


def test_duracion_desde_la_variable_de_entorno_se_respeta(monkeypatch):
    # Preparar
    monkeypatch.setenv("FLASK_JWT_DURACION_SEGUNDOS", "5")
    app = create_app({"ENTORNO": "pruebas"})

    # Ejecutar
    with app.app_context():
        db.create_all()
        usuarios.crear("beto", CONTRASENA_PERSONAL, "personal")
        respuesta = pedir_token_de_beto(app.test_client())
        db.session.remove()
        db.engine.dispose()

    # Verificar
    assert respuesta.get_json()["expires_in"] == 5


@pytest.mark.parametrize(
    "valor",
    ["0", "-5", "quince", "1.5", "true"],
    ids=["cero", "negativo", "texto", "decimal", "valor-logico"],
)
def test_duracion_invalida_impide_arrancar_y_nombra_la_variable(monkeypatch, valor):
    # Preparar
    monkeypatch.setenv("FLASK_JWT_DURACION_SEGUNDOS", valor)

    # Ejecutar y verificar
    with pytest.raises(ConfiguracionIncompleta, match="FLASK_JWT_DURACION_SEGUNDOS debe ser"):
        create_app({"ENTORNO": "pruebas"})


def test_token_de_un_segundo_se_rechaza_cuando_vence(
    app, cliente, personal, refaccion, monkeypatch
):
    # Preparar: vida de 1 segundo y un reloj atrasado 2 segundos al emitir
    app.config["JWT_DURACION"] = timedelta(seconds=1)
    hace_dos_segundos = paso4_token_de_acceso.ahora_utc() - timedelta(seconds=2)
    monkeypatch.setattr(paso4_token_de_acceso, "ahora_utc", lambda: hace_dos_segundos)
    token = pedir_token_de_beto(cliente).get_json()["access_token"]

    # Ejecutar
    respuesta = cliente.patch(
        f"/api/productos/{refaccion.id}",
        json={"existencias": 1},
        headers={"Authorization": f"Bearer {token}"},
    )

    # Verificar
    assert respuesta.status_code == 401
    assert respuesta.get_json()["error_description"] == "El token de acceso venció; pide uno nuevo."
