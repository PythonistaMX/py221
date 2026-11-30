"""API (interfaz para otros programas) de usuarios con ``MethodView``.

Todo aquí exige el ámbito ``usuarios:administrar``, que solo tiene el rol
«admin». Un token de «personal» recibe 403.
"""

from flask import Blueprint, jsonify, request
from flask.views import MethodView

from catalogo.autenticacion.paso4_token_de_acceso import ADMINISTRAR_USUARIOS
from catalogo.autenticacion.paso5_oauth2 import ambito_requerido
from catalogo.errores import DatosInvalidos
from catalogo.usuarios import servicios

bp = Blueprint("api_usuarios", __name__, url_prefix="/api/usuarios")


@bp.errorhandler(DatosInvalidos)
def datos_invalidos(error):
    """Convierte un error de validación en 400 con el motivo."""
    return jsonify(error=str(error)), 400


class UsuariosAPI(MethodView):
    """Colección ``/api/usuarios``: listar y dar de alta (solo admin)."""

    decorators = (ambito_requerido(ADMINISTRAR_USUARIOS),)

    def get(self):
        """Lista los usuarios sin su hash."""
        return jsonify([u.como_dict() for u in servicios.listar()])

    def post(self):
        """Da de alta un usuario a partir de un objeto JSON."""
        datos = request.get_json(silent=True)
        if not isinstance(datos, dict):
            raise DatosInvalidos("El cuerpo debe ser un objeto JSON.")
        usuario = servicios.crear(
            datos.get("nombre_usuario"), datos.get("contrasena"), datos.get("rol")
        )
        return jsonify(usuario.como_dict()), 201


bp.add_url_rule("", view_func=UsuariosAPI.as_view("coleccion"))
