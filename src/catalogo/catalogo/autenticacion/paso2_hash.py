"""Paso 2: guardar el hash de la contraseña, nunca la contraseña.

Un hash es el resultado de una función de un solo sentido: de la contraseña
se obtiene el hash, pero del hash no se puede volver a la contraseña. Si
alguien roba la base de datos, solo se lleva hashes.

Antes de calcular el hash se agrega una sal: un valor aleatorio distinto
para cada usuario. Así, dos personas con la misma contraseña tienen hashes
distintos y no sirven las tablas de hashes precalculados.

Usamos ``werkzeug.security``, que ya viene con Flask. Su función por omisión
(scrypt) es lenta a propósito: probar millones de contraseñas cuesta
demasiado tiempo. El texto que devuelve guarda el método, la sal y el hash.
"""

from functools import cache

from sqlalchemy import select
from werkzeug.security import check_password_hash, generate_password_hash

from catalogo.extensiones import db
from catalogo.usuarios.modelo import Usuario

LONGITUD_MINIMA = 12


class CredencialesInvalidas(Exception):
    """El usuario no existe, está desactivado o la contraseña no coincide."""


class ContrasenaDebil(ValueError):
    """La contraseña nueva no cumple la longitud mínima."""


def generar_hash(contrasena: str) -> str:
    """Calcula el hash con sal de una contraseña nueva.

    Si la contraseña tiene menos de ``LONGITUD_MINIMA`` caracteres, lanza
    ``ContrasenaDebil`` y no se calcula nada.
    """
    if len(contrasena) < LONGITUD_MINIMA:
        raise ContrasenaDebil(f"La contraseña debe tener al menos {LONGITUD_MINIMA} caracteres.")
    return generate_password_hash(contrasena)


def verificar_contrasena(hash_guardado: str, contrasena: str) -> bool:
    """Indica si la contraseña presentada produce el hash guardado.

    Se usa la misma sal guardada en el hash; si no coincide, devuelve
    ``False`` (nunca lanza error por una contraseña incorrecta).
    """
    return check_password_hash(hash_guardado, contrasena)


@cache
def _hash_de_relleno() -> str:
    """Hash de una contraseña que nadie tiene, para igualar tiempos."""
    return generate_password_hash("relleno-para-igualar-tiempos")


def autenticar(nombre_usuario: str, contrasena: str) -> Usuario:
    """Comprueba usuario y contraseña y devuelve al usuario si coinciden.

    Si falla, lanza ``CredencialesInvalidas`` con el mismo mensaje tanto si
    el usuario no existe como si la contraseña es incorrecta: así no se
    revela qué nombres de usuario existen. Cuando el usuario no existe se
    verifica igual un hash de relleno, para que la respuesta tarde lo mismo.
    """
    usuario = db.session.scalar(select(Usuario).where(Usuario.nombre_usuario == nombre_usuario))
    hash_guardado = usuario.hash_contrasena if usuario else _hash_de_relleno()
    coincide = verificar_contrasena(hash_guardado, contrasena)
    if usuario is None or not coincide or not usuario.activo:
        raise CredencialesInvalidas("Usuario o contraseña incorrectos.")
    return usuario
