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


class Categoria(StrEnum):
    """Categorías del catálogo. Se guardan como texto, sin acentos."""

    FRENOS = "frenos"
    TRANSMISION = "transmision"
    RUEDAS = "ruedas"
    ILUMINACION = "iluminacion"


class Estado(StrEnum):
    """Estados posibles de una refacción. Se guardan como texto.

    Regla, pensada para que no haya dos fuentes de verdad:

    - «disponible» y «agotado» no se escriben a mano: se calculan a partir
      de las existencias cada vez que cambian (ver ``estado_segun_existencias``).
      Con 0 existencias, la refacción está agotada; con 1 o más, disponible.
    - «descontinuado» sí es una decisión explícita (solo del rol «admin») y
      es definitiva: una refacción descontinuada ya no cambia de estado.
    """

    DISPONIBLE = "disponible"
    AGOTADO = "agotado"
    DESCONTINUADO = "descontinuado"


DISPONIBLE = Estado.DISPONIBLE
AGOTADO = Estado.AGOTADO
DESCONTINUADO = Estado.DESCONTINUADO
ESTADOS = tuple(Estado)
CATEGORIAS = tuple(Categoria)

__all__ = [
    "AGOTADO",
    "CATEGORIAS",
    "DESCONTINUADO",
    "DISPONIBLE",
    "ESTADOS",
    "Categoria",
    "DatosInvalidos",
    "Estado",
    "Producto",
]


class Producto(db.Model):
    """Una refacción: identificador, nombre, categoría, estado, precio y existencias."""

    __tablename__ = "productos"
    __table_args__ = (
        CheckConstraint("existencias >= 0", name="existencias_no_negativas"),
        CheckConstraint("precio > 0", name="precio_positivo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    identificador: Mapped[str] = mapped_column(String(20), unique=True)
    nombre: Mapped[str] = mapped_column(String(120))
    categoria: Mapped[str] = mapped_column(String(20))
    estado: Mapped[str] = mapped_column(String(20), default=Estado.DISPONIBLE)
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
            "categoria": str(self.categoria),
            "estado": str(self.estado),
            "precio": f"{self.precio:.2f}",
            "existencias": self.existencias,
        }


def leer_precio(valor) -> Decimal:
    """Convierte el precio recibido en un ``Decimal`` con dos decimales.

    Una refacción siempre cuesta algo: si el valor no es un número, o es
    cero o negativo, lanza ``DatosInvalidos`` con un mensaje que explica qué
    se esperaba.
    """
    try:
        precio = Decimal(str(valor)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        raise DatosInvalidos("El precio debe ser un número, por ejemplo 249.90.") from None
    if not precio.is_finite():
        raise DatosInvalidos("El precio debe ser un número, por ejemplo 249.90.")
    if precio <= 0:
        raise DatosInvalidos("El precio debe ser mayor que cero.")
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


def leer_categoria(valor) -> Categoria:
    """Convierte el texto recibido en una ``Categoria``.

    Si no es una de las cuatro categorías, lanza ``DatosInvalidos`` con la
    lista de las permitidas.
    """
    try:
        return Categoria(str(valor).strip())
    except ValueError:
        permitidas = ", ".join(CATEGORIAS)
        raise DatosInvalidos(f"Categoría desconocida: {valor}. Usa una de: {permitidas}.") from None


def estado_segun_existencias(estado_actual: str | None, existencias: int) -> Estado:
    """Calcula el estado que corresponde a unas existencias.

    Un descontinuado sigue descontinuado. Si no, 0 existencias quiere decir
    «agotado» y 1 o más, «disponible». Nunca falla.
    """
    if estado_actual == DESCONTINUADO:
        return DESCONTINUADO
    return AGOTADO if existencias == 0 else DISPONIBLE
