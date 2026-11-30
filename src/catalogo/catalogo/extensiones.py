"""Extensiones de Flask, creadas sin aplicación (patrón *app factory*).

Cada extensión se crea aquí una sola vez y se conecta a la aplicación dentro
de ``create_app`` con ``init_app``. Así los módulos pueden importarlas sin
crear importaciones circulares.
"""

from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy.orm import DeclarativeBase


class Modelo(DeclarativeBase):
    """Clase base de los modelos, al estilo de SQLAlchemy 2.x."""


db = SQLAlchemy(model_class=Modelo)
gestor_de_acceso = LoginManager()
csrf = CSRFProtect()
