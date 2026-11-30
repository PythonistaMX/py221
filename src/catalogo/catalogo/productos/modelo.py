"""Modelo del dominio: una refacción del catálogo de un taller de bicicletas.

Esta es la única pieza que conoce el caso de ejemplo. Si el caso cambiara,
se sustituye este paquete (``productos``) y el resto de la aplicación
(configuración, autenticación, CLI) queda igual.
"""

from decimal import Decimal, InvalidOperation
from enum import StrEnum

from sqlalchemy import CheckConstraint, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from catalogo.errores import DatosInvalidos
from catalogo.extensiones import db



class Estado(StrEnum):
    """Estados posibles de una refacción. Se guardan como texto."""

    ACTIVO = "activo"
    DESCONTINUADO = "descontinuado"


ACTIVO = Estado.ACTIVO
DESCONTINUADO = Estado.DESCONTINUADO
ESTADOS = tuple(Estado)

__all__ = ["ACTIVO", "DESCONTINUADO", "ESTADOS", "DatosInvalidos", "Estado", "Producto"]


class Producto(db.Model):
    """Una refacción: identificador, nombre, categoría, estado, precio y existencias."""

    __tablename__ = "productos"
    __table_args__ = (
        CheckConstraint("existencias >= 0", name="existencias_no_negativas"),
        CheckConstraint("precio >= 0", name="precio_no_negativo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    identificador: Mapped[str] = mapped_column(String(20), unique=True)
    nombre: Mapped[str] = mapped_column(String(120))
    categoria: Mapped[str] = mapped_column(String(60))
    estado: Mapped[str] = mapped_column(String(20), default=Estado.ACTIVO)
    precio: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    existencias: Mapped[int] = mapped_column(default=0)

    def como_dict(self) -> dict:
        """Devuelve la refacción lista para convertirse en JSON.

        El precio viaja como texto («249.90») para no perder centavos: un
        número de punto flotante no representa exactamente 0.10.
        """
        return {
            "id": self.id,
            "identificador": self.identificador,
            "nombre": self.nombre,
            "categoria": self.categoria,
            "estado": str(self.estado),
            "precio": f"{self.precio:.2f}",
            "existencias": self.existencias,
        }


def leer_precio(valor) -> Decimal:
    """Convierte el precio recibido en un ``Decimal`` con dos decimales.

    Si el valor no es un número o es negativo, lanza ``DatosInvalidos`` con
    un mensaje que explica qué se esperaba.
    """
    try:
        precio = Decimal(str(valor)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        raise DatosInvalidos("El precio debe ser un número, por ejemplo 249.90.") from None
    if precio < 0:
        raise DatosInvalidos("El precio no puede ser negativo.")
    return precio


def leer_existencias(valor) -> int:
    """Convierte las existencias recibidas en un entero mayor o igual a cero.

    Rechaza textos, decimales y valores lógicos (``True`` también es un
    entero en Python) con ``DatosInvalidos``.
    """
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise DatosInvalidos("Las existencias deben ser un número entero.")
    if valor < 0:
        raise DatosInvalidos("Las existencias no pueden ser negativas.")
    return valor
