"""Configuración por entorno: las claves solo llegan por variables de entorno."""

import pytest

from catalogo import ConfiguracionIncompleta, create_app


def test_crear_app_sin_secret_key_fuera_de_pruebas_falla_con_mensaje(monkeypatch):
    # Preparar
    monkeypatch.delenv("FLASK_SECRET_KEY", raising=False)
    monkeypatch.setenv("FLASK_JWT_SECRET_KEY", "valor-de-prueba")

    # Ejecutar y verificar
    with pytest.raises(ConfiguracionIncompleta, match="FLASK_SECRET_KEY"):
        create_app({"ENTORNO": "desarrollo"})


def test_crear_app_sin_clave_jwt_fuera_de_pruebas_falla_con_mensaje(monkeypatch):
    monkeypatch.setenv("FLASK_SECRET_KEY", "valor-de-prueba")
    monkeypatch.delenv("FLASK_JWT_SECRET_KEY", raising=False)

    with pytest.raises(ConfiguracionIncompleta, match="FLASK_JWT_SECRET_KEY"):
        create_app({"ENTORNO": "desarrollo"})


def test_crear_app_lee_las_claves_del_entorno(monkeypatch):
    # Preparar
    monkeypatch.setenv("FLASK_SECRET_KEY", "clave-desde-entorno")
    monkeypatch.setenv("FLASK_JWT_SECRET_KEY", "clave-jwt-desde-entorno")

    # Ejecutar
    app = create_app({"ENTORNO": "desarrollo"})

    # Verificar
    assert app.config["SECRET_KEY"] == "clave-desde-entorno"


def test_crear_app_con_entorno_desconocido_falla_con_mensaje():
    with pytest.raises(ConfiguracionIncompleta, match="no existe"):
        create_app({"ENTORNO": "inventado"})


def test_produccion_apaga_la_ruta_del_paso0_y_exige_https_en_la_cookie(monkeypatch):
    monkeypatch.setenv("FLASK_SECRET_KEY", "valor-de-prueba")
    monkeypatch.setenv("FLASK_JWT_SECRET_KEY", "valor-de-prueba")

    app = create_app({"ENTORNO": "produccion"})

    assert app.config["SESSION_COOKIE_SECURE"] is True
    assert app.test_client().post("/paso0/descontinuar").status_code == 404
