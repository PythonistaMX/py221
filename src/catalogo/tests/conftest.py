"""Fixtures compartidas por las pruebas del catálogo.

Cada prueba recibe una aplicación nueva con una base SQLite en memoria:
nada se comparte entre pruebas y no hace falta red ni secretos reales.
Las contraseñas de aquí son de prueba y no protegen nada.
"""

import pytest
from catalogo.autenticacion.paso4_token_de_acceso import emitir_token_para
from catalogo.extensiones import db
from catalogo.productos import servicios as productos
from catalogo.usuarios import servicios as usuarios

from catalogo import create_app

CONTRASENA_PERSONAL = "contrasena-de-prueba-personal"
CONTRASENA_ADMIN = "contrasena-de-prueba-admin"


@pytest.fixture
def app():
    """Aplicación en entorno de pruebas con las tablas recién creadas."""
    aplicacion = create_app({"ENTORNO": "pruebas"})
    with aplicacion.app_context():
        db.create_all()
        yield aplicacion
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def cliente(app):
    """Cliente de pruebas de Flask: hace peticiones sin levantar un servidor."""
    return app.test_client()


@pytest.fixture
def personal(app):
    """Usuario con rol «personal» (puede editar precio y existencias)."""
    return usuarios.crear("beto", CONTRASENA_PERSONAL, "personal")


@pytest.fixture
def admin(app):
    """Usuario con rol «admin» (además descontinúa y administra usuarios)."""
    return usuarios.crear("ana", CONTRASENA_ADMIN, "admin")


@pytest.fixture
def refaccion(app):
    """Una refacción activa del catálogo."""
    return productos.crear(
        {
            "identificador": "FRE-001",
            "nombre": "Pastillas de freno de disco",
            "categoria": "frenos",
            "precio": "189.00",
            "existencias": 24,
        }
    )


@pytest.fixture
def encabezado_personal(personal):
    """Encabezado ``Authorization`` con un token de acceso de «personal»."""
    return {"Authorization": f"Bearer {emitir_token_para(personal)}"}


@pytest.fixture
def encabezado_admin(admin):
    """Encabezado ``Authorization`` con un token de acceso de «admin»."""
    return {"Authorization": f"Bearer {emitir_token_para(admin)}"}


def iniciar_sesion(cliente, nombre_usuario, contrasena):
    """Envía el formulario de inicio de sesión y devuelve la respuesta."""
    return cliente.post(
        "/iniciar-sesion", data={"nombre_usuario": nombre_usuario, "contrasena": contrasena}
    )


@pytest.fixture
def navegador_personal(cliente, personal):
    """Cliente con la sesión de «personal» ya iniciada (trae la cookie)."""
    iniciar_sesion(cliente, "beto", CONTRASENA_PERSONAL)
    return cliente


@pytest.fixture
def navegador_admin(cliente, admin):
    """Cliente con la sesión de «admin» ya iniciada (trae la cookie)."""
    iniciar_sesion(cliente, "ana", CONTRASENA_ADMIN)
    return cliente
