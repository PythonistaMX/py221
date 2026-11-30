"""Paso 0: autenticar frente a autorizar, sin código de seguridad.

Autenticar es comprobar quién hace la petición. Autorizar es decidir si esa
persona tiene permiso para lo que pide. Son dos preguntas distintas y cada
una tiene su respuesta de error en HTTP (HyperText Transfer Protocol, el
protocolo de la web):

- 401 (no autenticado): no sabemos quién eres.
- 403 (no autorizado): sabemos quién eres, pero no tienes permiso.

Aquí la «identidad» llega en el encabezado ``X-Usuario-Demo`` y cualquiera
puede escribirlo: no hay ninguna seguridad. Sirve solo para ver las dos
preguntas por separado antes de resolver la primera de verdad (pasos 1 a 5).
Por eso esta ruta se apaga en producción (``PASO0_DEMO = False``).

Regla de ejemplo, la misma del catálogo: consultar es público; descontinuar
una refacción es solo para el rol «admin».
"""

from flask import Blueprint, jsonify, request

bp = Blueprint("paso0", __name__, url_prefix="/paso0")

# Personas de mentira para la demostración: nombre -> rol. No hay contraseñas.
PERSONAS_DEMO = {"ana": "admin", "beto": "personal"}


def quien_pide() -> str | None:
    """Responde «¿quién hace la petición?» (autenticar, en versión de juguete).

    Devuelve el nombre si es una persona conocida; si el encabezado falta o
    trae un nombre desconocido, devuelve ``None``: no hay identidad.
    """
    nombre = request.headers.get("X-Usuario-Demo")
    return nombre if nombre in PERSONAS_DEMO else None


def puede_descontinuar(nombre: str) -> bool:
    """Responde «¿tiene permiso para descontinuar?» (autorizar).

    Solo el rol «admin» puede; cualquier otro rol recibe ``False``.
    """
    return PERSONAS_DEMO[nombre] == "admin"


@bp.get("/catalogo")
def consultar_catalogo():
    """Consultar es público: no se pregunta quién eres."""
    return jsonify(mensaje="Cualquiera puede consultar el catálogo.")


@bp.post("/descontinuar")
def descontinuar():
    """Acción protegida: primero se autentica y después se autoriza."""
    nombre = quien_pide()
    if nombre is None:
        return jsonify(error="No autenticado: no sabemos quién eres."), 401
    if not puede_descontinuar(nombre):
        return jsonify(error=f"No autorizado: {nombre} no tiene el rol admin."), 403
    return jsonify(mensaje=f"{nombre} puede descontinuar refacciones.")
