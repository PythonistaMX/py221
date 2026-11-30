"""Catálogo de refacciones de un taller de bicicletas (curso py221, Flask 3).

``create_app`` arma la aplicación (patrón *app factory*): lee la
configuración del entorno, conecta las extensiones y registra los
*blueprints* (grupos de rutas).
"""

import os
from datetime import timedelta

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from catalogo.config import CLAVES_OBLIGATORIAS, ENTORNOS
from catalogo.extensiones import csrf, db, gestor_de_acceso


class ConfiguracionIncompleta(RuntimeError):
    """Falta una variable de entorno obligatoria o su valor no es válido."""


def cargar_configuracion(app: Flask, entorno: str, ajustes: dict | None) -> None:
    """Carga la clase del entorno, luego las variables ``FLASK_*`` y los ajustes.

    Siempre valida ``FLASK_JWT_DURACION_SEGUNDOS``. Fuera de pruebas, si falta ``SECRET_KEY`` o ``JWT_SECRET_KEY`` lanza
    ``ConfiguracionIncompleta`` con el nombre exacto de la variable: es
    mejor no arrancar que firmar cookies o tokens con una clave vacía.
    """
    if entorno not in ENTORNOS:
        raise ConfiguracionIncompleta(
            f"CATALOGO_ENTORNO={entorno!r} no existe; usa {', '.join(ENTORNOS)}."
        )
    app.config.from_object(ENTORNOS[entorno])
    app.config.from_prefixed_env()
    app.config.update(ajustes or {})
    # La variable llega como número de segundos (por ejemplo 900); PyJWT
    # necesita un intervalo de tiempo (timedelta) para calcular cuándo vence
    # el token, así que aquí se convierte y se valida una sola vez.
    app.config["JWT_DURACION"] = leer_duracion_del_token(app.config["JWT_DURACION_SEGUNDOS"])
    if not app.testing:
        faltan = [f"FLASK_{c}" for c in CLAVES_OBLIGATORIAS if not app.config.get(c)]
        if faltan:
            raise ConfiguracionIncompleta(
                f"Faltan variables de entorno: {', '.join(faltan)}. Ver .env.example."
            )


def leer_duracion_del_token(valor) -> timedelta:
    """Convierte ``FLASK_JWT_DURACION_SEGUNDOS`` en la vida del token de acceso.

    Flask lee la variable como número si puede (``"900"`` se vuelve 900).
    Si no es un entero mayor que cero (por ejemplo ``0``, ``-5``, ``1.5``
    o ``quince``), lanza ``ConfiguracionIncompleta`` nombrando la variable:
    la aplicación no arranca con una duración sin sentido.
    """
    if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
        raise ConfiguracionIncompleta(
            "FLASK_JWT_DURACION_SEGUNDOS debe ser un número entero de segundos mayor que "
            f"cero (por ejemplo 900); se recibió {valor!r}."
        )
    return timedelta(seconds=valor)


def registrar_errores(app: Flask) -> None:
    """Responde los errores HTTP en JSON dentro de ``/api`` y en HTML fuera."""

    @app.errorhandler(HTTPException)
    def error_http(error: HTTPException):
        if request.path.startswith("/api/"):
            return jsonify(error=error.description), error.code
        return render_template("error.html", error=error), error.code


def registrar_blueprints(app: Flask) -> None:
    """Conecta los grupos de rutas: autenticación, catálogo y usuarios."""
    from catalogo.autenticacion import (
        paso0_autenticar_y_autorizar,
        paso1_sesion_y_cookie,
        paso3_flask_login,
        paso5_oauth2,
    )
    from catalogo.productos import api as api_productos
    from catalogo.productos import web as web_productos
    from catalogo.usuarios import api as api_usuarios
    from catalogo.usuarios import web as web_usuarios

    if app.config["PASO0_DEMO"]:
        app.register_blueprint(paso0_autenticar_y_autorizar.bp)
    app.register_blueprint(paso1_sesion_y_cookie.bp)
    app.register_blueprint(paso3_flask_login.bp)
    for bp in (paso5_oauth2.bp, api_productos.bp, api_usuarios.bp):
        # La API usa token de acceso, no cookie: no aplica la protección CSRF.
        csrf.exempt(bp)
        app.register_blueprint(bp)
    app.register_blueprint(web_productos.bp)
    app.register_blueprint(web_usuarios.bp)


def create_app(ajustes: dict | None = None) -> Flask:
    """Crea la aplicación lista para usarse.

    El entorno sale de ``CATALOGO_ENTORNO`` («desarrollo» por omisión);
    ``ajustes`` sobrescribe valores, útil en pruebas.
    """
    app = Flask(__name__, instance_relative_config=True)
    entorno = (ajustes or {}).get("ENTORNO") or os.environ.get("CATALOGO_ENTORNO", "desarrollo")
    cargar_configuracion(app, entorno, ajustes)
    db.init_app(app)
    gestor_de_acceso.init_app(app)
    csrf.init_app(app)
    registrar_errores(app)
    registrar_blueprints(app)
    from catalogo import cli

    cli.registrar(app)
    return app
