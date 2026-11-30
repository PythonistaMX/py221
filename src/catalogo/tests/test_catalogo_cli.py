"""Comandos de ``flask --app catalogo``."""

from catalogo.autenticacion.paso2_hash import autenticar
from catalogo.extensiones import db
from catalogo.productos.modelo import Producto
from sqlalchemy import func, select


def test_cargar_ejemplos_dos_veces_no_duplica(app):
    # Preparar
    ejecutor = app.test_cli_runner()
    ejecutor.invoke(args=["cargar-ejemplos"])

    # Ejecutar
    resultado = ejecutor.invoke(args=["cargar-ejemplos"])

    # Verificar
    assert "Refacciones agregadas: 0." in resultado.output
    assert db.session.scalar(select(func.count()).select_from(Producto)) == 6


def test_crear_usuario_pide_la_contrasena_sin_mostrarla(app):
    # Ejecutar: la contraseña llega por la entrada estándar, dos veces
    resultado = app.test_cli_runner().invoke(
        args=["crear-usuario", "ana", "--rol", "admin"],
        input="contrasena-de-prueba-cli\ncontrasena-de-prueba-cli\n",
    )

    # Verificar
    assert resultado.exit_code == 0
    assert autenticar("ana", "contrasena-de-prueba-cli").rol == "admin"


def test_crear_usuario_con_contrasena_corta_sale_con_error(app):
    resultado = app.test_cli_runner().invoke(args=["crear-usuario", "ana"], input="corta\ncorta\n")

    assert resultado.exit_code == 1
    assert "al menos 12 caracteres" in resultado.output


def test_semilla_cubre_las_cuatro_categorias_y_un_agotado(app):
    # Ejecutar
    app.test_cli_runner().invoke(args=["cargar-ejemplos"])

    # Verificar
    productos = db.session.scalars(select(Producto)).all()
    assert {p.categoria for p in productos} == {"frenos", "transmision", "ruedas", "iluminacion"}
    assert {p.identificador for p in productos if p.estado == "agotado"} == {"ILU-002"}
