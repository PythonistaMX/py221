"""Paso 5: OAuth 2.0 con el flujo de contraseña, y la API protegida.

API (Application Programming Interface) es la interfaz que usan otros
programas; aquí, las rutas ``/api/...`` que responden JSON (JavaScript
Object Notation, texto con datos estructurados).

OAuth 2.0 es un estándar que dice cómo un cliente obtiene un token de
acceso y cómo lo presenta. Tiene varios flujos; aquí usamos el más simple,
el flujo de contraseña (*resource owner password*): el cliente envía usuario
y contraseña a ``/api/token`` y recibe un token de acceso.

Nota de rigor: este flujo solo es aceptable cuando el cliente es de la misma
organización que el servidor, como un script del propio taller. Las
recomendaciones actuales lo desaconsejan para aplicaciones de terceros,
que usan el flujo de código de autorización (se ve en otros cursos).

Respuestas de error, como indica el estándar:

- 400 ``invalid_grant``: usuario o contraseña incorrectos.
- 401 ``invalid_token``: falta el token, venció o la firma no es válida.
- 403 ``insufficient_scope``: el token es válido, pero su ámbito no cubre
  la operación (por ejemplo, personal intentando descontinuar).
"""

from functools import wraps

from flask import Blueprint, current_app, g, jsonify, request

from catalogo.autenticacion.paso2_hash import CredencialesInvalidas, autenticar
from catalogo.autenticacion.paso4_token_de_acceso import (
    TokenInvalido,
    ambitos_para,
    emitir_token_para,
    verificar_token_de_la_app,
)
from catalogo.extensiones import db
from catalogo.usuarios.modelo import Usuario

bp = Blueprint("oauth2", __name__, url_prefix="/api")


def error_oauth(codigo: str, descripcion: str, estado: int):
    """Arma una respuesta de error con el formato de OAuth 2.0.

    En 401 y 403 añade el encabezado ``WWW-Authenticate``, que le dice al
    cliente qué tipo de credencial se espera (``Bearer``).
    """
    respuesta = jsonify(error=codigo, error_description=descripcion)
    respuesta.status_code = estado
    if estado in (401, 403):
        respuesta.headers["WWW-Authenticate"] = f'Bearer error="{codigo}"'
    return respuesta


@bp.post("/token")
def pedir_token():
    """Entrega un token de acceso a cambio de usuario y contraseña.

    Los datos llegan como formulario (``grant_type=password``, ``username``,
    ``password`` y, opcionalmente, ``scope``), tal como lo pide el estándar.
    """
    datos = request.form
    if datos.get("grant_type") != "password":
        return error_oauth("unsupported_grant_type", "Solo se admite grant_type=password.", 400)
    if not datos.get("username") or not datos.get("password"):
        return error_oauth("invalid_request", "Faltan username o password.", 400)
    try:
        usuario = autenticar(datos["username"], datos["password"])
    except CredencialesInvalidas as error:
        return error_oauth("invalid_grant", str(error), 400)
    pedidos = datos["scope"].split() if datos.get("scope") else None
    duracion = current_app.config["JWT_DURACION"]
    return jsonify(
        access_token=emitir_token_para(usuario, pedidos),
        token_type="Bearer",
        expires_in=int(duracion.total_seconds()),
        scope=" ".join(ambitos_para(usuario, pedidos)),
    )


def leer_token_del_encabezado() -> str | None:
    """Extrae el token de ``Authorization: Bearer <token>``; si falta, ``None``."""
    tipo, _, token = request.headers.get("Authorization", "").partition(" ")
    if tipo.lower() != "bearer" or not token.strip():
        return None
    return token.strip()


def ambito_requerido(ambito: str | None = None):
    """Protege una operación de la API: primero autentica y después autoriza.

    Sin token o con un token inválido responde 401. Si el token es válido
    pero no incluye ``ambito``, responde 403. Si todo está bien, deja al
    usuario en ``g.usuario`` para la operación.
    """

    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            token = leer_token_del_encabezado()
            if token is None:
                return error_oauth("invalid_token", "Falta el token de acceso.", 401)
            try:
                carga = verificar_token_de_la_app(token)
            except TokenInvalido as error:
                return error_oauth("invalid_token", str(error), 401)
            usuario = db.session.get(Usuario, int(carga["sub"]))
            if usuario is None or not usuario.activo:
                return error_oauth("invalid_token", "El usuario ya no está activo.", 401)
            if ambito and ambito not in carga.get("scope", "").split():
                return error_oauth("insufficient_scope", f"Se requiere el ámbito {ambito}.", 403)
            g.usuario = usuario
            return funcion(*args, **kwargs)

        return envoltura

    return decorador
