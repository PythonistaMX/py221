"""Configuración de la aplicación por entorno.

Hay tres entornos: «desarrollo», «pruebas» y «produccion». Se elige con la
variable de entorno ``CATALOGO_ENTORNO`` (por omisión, «desarrollo»).

Regla de oro: ninguna clave ni contraseña vive en este archivo. Las claves
se leen de variables de entorno con el prefijo ``FLASK_`` (por ejemplo,
``FLASK_SECRET_KEY`` se convierte en ``SECRET_KEY``) mediante
``app.config.from_prefixed_env()``.
"""


class Base:
    """Valores comunes a todos los entornos."""

    # Base de datos SQLite en la carpeta «instance» de Flask (no se versiona).
    SQLALCHEMY_DATABASE_URI = "sqlite:///catalogo.db"

    # La cookie de sesión no se puede leer desde JavaScript (HttpOnly) y el
    # navegador no la envía en peticiones que vienen de otros sitios (Lax).
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Datos del token de acceso (JWT, JSON Web Token).
    JWT_EMISOR = "catalogo-py221"
    # Vida del token de acceso en segundos. Se cambia con la variable de
    # entorno FLASK_JWT_DURACION_SEGUNDOS; en clase, bájala a 5 para ver
    # cómo vence un token.
    JWT_DURACION_SEGUNDOS = 900

    # Ruta de demostración del paso 0 (no tiene seguridad real).
    PASO0_DEMO = True

    TESTING = False


class Desarrollo(Base):
    """Entorno local del estudiante."""

    DEBUG = True


class Pruebas(Base):
    """Entorno de pytest: base de datos en memoria y claves de prueba.

    Las claves de este entorno no son secretas: solo existen para que las
    pruebas firmen cookies y tokens sin depender de variables de entorno.
    """

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SECRET_KEY = "clave-solo-para-pruebas"
    JWT_SECRET_KEY = "clave-jwt-solo-para-pruebas-de-32-bytes"
    # La protección CSRF (Cross-Site Request Forgery, falsificación de
    # peticiones entre sitios) se apaga aquí para que las pruebas de
    # formularios sean legibles; una prueba dedicada la vuelve a encender.
    WTF_CSRF_ENABLED = False


class Produccion(Base):
    """Entorno de un servidor real: la cookie solo viaja por HTTPS."""

    SESSION_COOKIE_SECURE = True
    PASO0_DEMO = False


ENTORNOS = {"desarrollo": Desarrollo, "pruebas": Pruebas, "produccion": Produccion}

# Claves que deben existir fuera del entorno de pruebas.
CLAVES_OBLIGATORIAS = ("SECRET_KEY", "JWT_SECRET_KEY")
