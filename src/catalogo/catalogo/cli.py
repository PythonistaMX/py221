"""Comandos de línea de órdenes (CLI, Command Line Interface) con ``flask``.

Ejemplos, desde ``src/catalogo``::

    flask --app catalogo crear-tablas
    flask --app catalogo cargar-ejemplos
    flask --app catalogo crear-usuario ana --rol admin

La contraseña se pide en pantalla sin mostrarse; nunca se pasa como
argumento, porque los argumentos quedan en el historial de la terminal.
"""

import click
from flask import Flask
from sqlalchemy import select

from catalogo.errores import DatosInvalidos
from catalogo.extensiones import db
from catalogo.productos import servicios as productos
from catalogo.productos.modelo import Producto
from catalogo.productos.semilla import EJEMPLOS
from catalogo.usuarios import servicios as usuarios
from catalogo.usuarios.modelo import ROLES


@click.command("crear-tablas")
def crear_tablas():
    """Crea las tablas que falten en la base de datos."""
    db.create_all()
    click.echo("Tablas listas.")


@click.command("cargar-ejemplos")
def cargar_ejemplos():
    """Agrega las refacciones de ejemplo que todavía no existan."""
    db.create_all()
    nuevas = 0
    for datos in EJEMPLOS:
        existe = db.session.scalar(
            select(Producto).where(Producto.identificador == datos["identificador"])
        )
        if not existe:
            productos.crear(dict(datos))
            nuevas += 1
    click.echo(f"Refacciones agregadas: {nuevas}.")


@click.command("crear-usuario")
@click.argument("nombre_usuario")
@click.option(
    "--rol", type=click.Choice([r.value for r in ROLES]), default="personal", show_default=True
)
@click.password_option(
    "--contrasena", prompt="Contraseña", confirmation_prompt="Repite la contraseña"
)
def crear_usuario(nombre_usuario, rol, contrasena):
    """Da de alta un usuario; si los datos no valen, explica por qué y sale con error."""
    db.create_all()
    try:
        usuarios.crear(nombre_usuario, contrasena, rol)
    except DatosInvalidos as error:
        raise click.ClickException(str(error)) from None
    click.echo(f"Usuario {nombre_usuario} creado con rol {rol}.")


def registrar(app: Flask) -> None:
    """Agrega los comandos a ``flask --app catalogo``."""
    for comando in (crear_tablas, cargar_ejemplos, crear_usuario):
        app.cli.add_command(comando)
