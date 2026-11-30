"""Paso 1: la sesión y la cookie.

HTTP (HyperText Transfer Protocol) no recuerda nada entre una petición y la
siguiente. Una sesión es la memoria que el servidor asocia a un navegador, y
la cookie es el dato que el navegador guarda y devuelve en cada petición
para que el servidor la reconozca.

En Flask, la sesión por omisión vive dentro de la propia cookie, firmada con
``SECRET_KEY``. El navegador puede leerla pero no modificarla: si alguien
altera la cookie, la firma ya no coincide y Flask la descarta como si no
existiera. Por eso ``SECRET_KEY`` debe ser secreta.

No se guarda nada confidencial en la sesión: firmada no quiere decir cifrada.
"""

from flask import Blueprint, jsonify, session

bp = Blueprint("paso1", __name__, url_prefix="/paso1")


@bp.get("/visitas")
def contar_visitas():
    """Cuenta cuántas veces este navegador ha pedido esta ruta.

    La primera respuesta incluye el encabezado ``Set-Cookie``. Si la
    siguiente petición no trae la cookie (cookie ausente) o la trae
    alterada, la cuenta vuelve a empezar en 1: para el servidor es un
    navegador nuevo.
    """
    session["visitas"] = session.get("visitas", 0) + 1
    return jsonify(visitas=session["visitas"])
