"""Operaciones del catálogo, compartidas por la API y las páginas web.

Aquí no se decide quién puede hacer qué (eso lo resuelven los decoradores
de autenticación); aquí solo se valida y se guarda.
"""

from sqlalchemy import select

from catalogo.extensiones import db
from catalogo.productos.modelo import (
    DESCONTINUADO,
    ESTADOS,
    DatosInvalidos,
    Producto,
    estado_segun_existencias,
    leer_categoria,
    leer_existencias,
    leer_precio,
)

CAMPOS_DE_ALTA = ("identificador", "nombre", "categoria", "precio", "existencias")
CAMPOS_EDITABLES = ("precio", "existencias")


def listar(categoria: str | None = None, estado: str | None = None) -> list[Producto]:
    """Devuelve las refacciones, filtradas por categoría o estado si se piden.

    Si el estado no es «disponible», «agotado» ni «descontinuado», o la
    categoría no existe, lanza ``DatosInvalidos``.
    """
    consulta = select(Producto).order_by(Producto.identificador)
    if categoria:
        consulta = consulta.where(Producto.categoria == leer_categoria(categoria))
    if estado:
        if estado not in ESTADOS:
            raise DatosInvalidos(f"Estado desconocido: {estado}.")
        consulta = consulta.where(Producto.estado == estado)
    return list(db.session.scalars(consulta))


def crear(datos: dict) -> Producto:
    """Da de alta una refacción; su estado sale de las existencias.

    Si falta un campo, sobra uno, un valor no es válido o el identificador ya
    existe, lanza ``DatosInvalidos`` y no se guarda nada.
    """
    faltan = [c for c in CAMPOS_DE_ALTA if c not in datos]
    if faltan:
        raise DatosInvalidos(f"Faltan campos: {', '.join(faltan)}.")
    sobran = sorted(set(datos) - set(CAMPOS_DE_ALTA))
    if sobran:
        raise DatosInvalidos(f"Campos no permitidos: {', '.join(sobran)}.")
    textos = {c: str(datos[c]).strip() for c in ("identificador", "nombre")}
    if not all(textos.values()):
        raise DatosInvalidos("Identificador y nombre no pueden ir vacíos.")
    if db.session.scalar(select(Producto).where(Producto.identificador == textos["identificador"])):
        raise DatosInvalidos(f"Ya existe el identificador {textos['identificador']}.")
    existencias = leer_existencias(datos["existencias"])
    producto = Producto(
        **textos,
        categoria=leer_categoria(datos["categoria"]),
        estado=estado_segun_existencias(None, existencias),
        precio=leer_precio(datos["precio"]),
        existencias=existencias,
    )
    db.session.add(producto)
    db.session.commit()
    return producto


def actualizar_precio_y_existencias(producto: Producto, datos: dict) -> Producto:
    """Cambia solo el precio y las existencias de una refacción.

    Cualquier otro campo, o un valor inválido, lanza ``DatosInvalidos``.
    Una refacción descontinuada ya no se edita. Al cambiar las existencias
    se recalcula el estado: 0 es «agotado» y 1 o más, «disponible».
    """
    otros = sorted(set(datos) - set(CAMPOS_EDITABLES))
    if otros:
        raise DatosInvalidos(
            f"Solo se pueden editar precio y existencias; sobran: {', '.join(otros)}."
        )
    if not datos:
        raise DatosInvalidos("No se recibió ningún cambio.")
    if producto.estado == DESCONTINUADO:
        raise DatosInvalidos("La refacción está descontinuada y ya no se edita.")
    if "precio" in datos:
        producto.precio = leer_precio(datos["precio"])
    if "existencias" in datos:
        producto.existencias = leer_existencias(datos["existencias"])
        producto.estado = estado_segun_existencias(producto.estado, producto.existencias)
    db.session.commit()
    return producto


def descontinuar(producto: Producto) -> Producto:
    """Marca la refacción como descontinuada en lugar de borrarla.

    Así se conserva el historial. Si ya estaba descontinuada, no cambia nada.
    """
    producto.estado = DESCONTINUADO
    db.session.commit()
    return producto
