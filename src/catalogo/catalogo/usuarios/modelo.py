"""Modelo de las personas que usan el catálogo y sus roles.

Hay dos roles:

- «personal»: personal del taller; puede cambiar precio y existencias.
- «admin»: además, puede descontinuar refacciones, darlas de alta y
  administrar usuarios.

Quien no ha iniciado sesión solo puede consultar el catálogo.
"""

from enum import StrEnum

from flask_login import UserMixin
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from catalogo.extensiones import db



class Rol(StrEnum):
    """Roles posibles de un usuario. Se guardan como texto."""

    PERSONAL = "personal"
    ADMIN = "admin"


PERSONAL = Rol.PERSONAL
ADMIN = Rol.ADMIN
ROLES = tuple(Rol)


class Usuario(UserMixin, db.Model):
    """Una persona del taller con su rol y el hash de su contraseña.

    Nunca se guarda la contraseña: solo su hash (ver
    ``catalogo.autenticacion.paso2_hash``).
    """

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre_usuario: Mapped[str] = mapped_column(String(40), unique=True)
    hash_contrasena: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(20), default=Rol.PERSONAL)
    activo: Mapped[bool] = mapped_column(default=True)

    @property
    def is_active(self) -> bool:
        """Flask-Login rechaza la sesión de un usuario desactivado."""
        return self.activo

    @property
    def es_admin(self) -> bool:
        """Indica si la persona tiene el rol «admin»."""
        return self.rol == ADMIN

    def como_dict(self) -> dict:
        """Datos públicos del usuario; el hash nunca sale de la base."""
        return {
            "id": self.id,
            "nombre_usuario": self.nombre_usuario,
            "rol": str(self.rol),
            "activo": self.activo,
        }
