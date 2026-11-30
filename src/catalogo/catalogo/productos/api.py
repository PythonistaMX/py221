"""API (interfaz para otros programas) del catálogo con ``MethodView``.

``MethodView`` es una clase de Flask en la que cada método HTTP (GET, POST,
PATCH, DELETE) es un método de Python con el mismo nombre. No hace falta
ninguna extensión de REST.

Quién puede qué (con el token de acceso del paso 5):

- Consultar (GET): público.
- Cambiar precio y existencias (PATCH): ámbito ``catalogo:editar``.
- Alta (POST) y descontinuar (DELETE): ámbito ``catalogo:administrar``.

DELETE no borra la fila: marca la refacción como «descontinuada».
"""

from flask import Blueprint, abort, jsonify, request
from flask.views import MethodView

from catalogo.autenticacion.paso4_token_de_acceso import ADMINISTRAR_CATALOGO, EDITAR
from catalogo.autenticacion.paso5_oauth2 import ambito_requerido
from catalogo.extensiones import db
from catalogo.productos import servicios
from catalogo.productos.modelo import DatosInvalidos, Producto

bp = Blueprint("api_productos", __name__, url_prefix="/api/productos")


@bp.errorhandler(DatosInvalidos)
def datos_invalidos(error):
    """Convierte un error de validación en 400 con el motivo."""
    return jsonify(error=str(error)), 400


def cuerpo_json() -> dict:
    """Lee el cuerpo como objeto JSON; si no lo es, lanza ``DatosInvalidos``."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        raise DatosInvalidos("El cuerpo debe ser un objeto JSON.")
    return datos


def buscar_o_404(producto_id: int) -> Producto:
    """Devuelve la refacción o responde 404 si no existe."""
    producto = db.session.get(Producto, producto_id)
    if producto is None:
        abort(404, description=f"No existe la refacción {producto_id}.")
    return producto


class ProductosAPI(MethodView):
    """Colección ``/api/productos``: consultar todas o dar de alta."""

    def get(self):
        """Lista el catálogo; acepta ``?categoria=`` y ``?estado=``."""
        productos = servicios.listar(request.args.get("categoria"), request.args.get("estado"))
        return jsonify([p.como_dict() for p in productos])

    @ambito_requerido(ADMINISTRAR_CATALOGO)
    def post(self):
        """Da de alta una refacción; responde 201 y su dirección."""
        producto = servicios.crear(cuerpo_json())
        respuesta = jsonify(producto.como_dict())
        respuesta.status_code = 201
        respuesta.headers["Location"] = f"/api/productos/{producto.id}"
        return respuesta


class ProductoAPI(MethodView):
    """Elemento ``/api/productos/<id>``: consultar, editar o descontinuar."""

    def get(self, producto_id: int):
        """Devuelve una refacción."""
        return jsonify(buscar_o_404(producto_id).como_dict())

    @ambito_requerido(EDITAR)
    def patch(self, producto_id: int):
        """Cambia precio o existencias (personal y admin)."""
        producto = servicios.actualizar_precio_y_existencias(
            buscar_o_404(producto_id), cuerpo_json()
        )
        return jsonify(producto.como_dict())

    @ambito_requerido(ADMINISTRAR_CATALOGO)
    def delete(self, producto_id: int):
        """Descontinúa la refacción (solo admin)."""
        return jsonify(servicios.descontinuar(buscar_o_404(producto_id)).como_dict())


bp.add_url_rule("", view_func=ProductosAPI.as_view("coleccion"))
bp.add_url_rule("/<int:producto_id>", view_func=ProductoAPI.as_view("elemento"))
