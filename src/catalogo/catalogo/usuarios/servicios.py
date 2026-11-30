"""Alta y consulta de usuarios (solo las usa el rol «admin»)."""

from sqlalchemy import select

from catalogo.autenticacion.paso2_hash import generar_hash
from catalogo.errores import DatosInvalidos
from catalogo.extensiones import db
from catalogo.usuarios.modelo import ROLES, Usuario


def listar() -> list[Usuario]:
    """Devuelve los usuarios ordenados por nombre."""
    return list(db.session.scalars(select(Usuario).order_by(Usuario.nombre_usuario)))


def crear(nombre_usuario: str, contrasena: str, rol: str) -> Usuario:
    """Da de alta un usuario guardando solo el hash de su contraseña.

    Si el rol no existe, el nombre está vacío o repetido, o la contraseña es
    corta, lanza ``DatosInvalidos`` y no se guarda nada.
    """
    nombre_usuario = (nombre_usuario or "").strip()
    if not nombre_usuario:
        raise DatosInvalidos("El nombre de usuario no puede ir vacío.")
    if rol not in ROLES:
        raise DatosInvalidos(f"Rol desconocido: {rol}. Usa {' o '.join(ROLES)}.")
    if db.session.scalar(select(Usuario).where(Usuario.nombre_usuario == nombre_usuario)):
        raise DatosInvalidos(f"Ya existe el usuario {nombre_usuario}.")
    try:
        hash_contrasena = generar_hash(contrasena or "")
    except ValueError as error:
        raise DatosInvalidos(str(error)) from None
    usuario = Usuario(nombre_usuario=nombre_usuario, hash_contrasena=hash_contrasena, rol=rol)
    db.session.add(usuario)
    db.session.commit()
    return usuario
