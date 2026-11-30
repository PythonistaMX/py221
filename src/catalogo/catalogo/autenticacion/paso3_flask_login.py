"""Paso 3: iniciar sesión y proteger vistas con Flask-Login.

Flask-Login automatiza lo que se vio en los pasos 1 y 2: tras autenticar
con usuario y contraseña, guarda el identificador del usuario en la sesión
(la cookie firmada) y, en cada petición, lo recupera como ``current_user``.

- ``login_required``: la vista exige haber iniciado sesión. Si la cookie
  falta, Flask-Login redirige a la página de inicio de sesión.
- ``rol_requerido``: además de iniciar sesión, la vista exige un rol. Si el
  rol no alcanza, responde 403 (autenticado, pero no autorizado).
"""

from functools import wraps
from urllib.parse import urlsplit

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired

from catalogo.autenticacion.paso2_hash import CredencialesInvalidas, autenticar
from catalogo.extensiones import db, gestor_de_acceso
from catalogo.usuarios.modelo import Usuario

bp = Blueprint("sesion", __name__)

OBLIGATORIO = "Este campo es obligatorio."

gestor_de_acceso.login_view = "sesion.iniciar"
gestor_de_acceso.login_message = "Inicia sesión para continuar."


@gestor_de_acceso.user_loader
def cargar_usuario(identificador: str) -> Usuario | None:
    """Recupera al usuario cuyo identificador viene en la sesión.

    Si ya no existe, devuelve ``None`` y Flask-Login lo trata como anónimo.
    """
    return db.session.get(Usuario, int(identificador))


def rol_requerido(*roles: str):
    """Protege una vista: primero exige sesión y después uno de los roles.

    Sin sesión, redirige a iniciar sesión (no autenticado). Con sesión pero
    con otro rol, responde 403 (no autorizado).
    """

    def decorador(vista):
        @wraps(vista)
        @login_required
        def envoltura(*args, **kwargs):
            if current_user.rol not in roles:
                abort(403)
            return vista(*args, **kwargs)

        return envoltura

    return decorador


class FormularioAcceso(FlaskForm):
    """Formulario de inicio de sesión (con protección CSRF: Cross-Site Request Forgery, falsificación de peticiones entre sitios)."""

    nombre_usuario = StringField("Usuario", validators=[DataRequired(OBLIGATORIO)])
    contrasena = PasswordField("Contraseña", validators=[DataRequired(OBLIGATORIO)])
    enviar = SubmitField("Iniciar sesión")


def es_destino_local(destino: str | None) -> bool:
    """Indica si ``next`` apunta a una ruta de este mismo sitio.

    Evita que un enlace malicioso use el inicio de sesión para redirigir a
    otro sitio después de autenticar (redirección abierta).
    """
    if not destino:
        return False
    partes = urlsplit(destino)
    return not partes.scheme and not partes.netloc and destino.startswith("/")


@bp.route("/iniciar-sesion", methods=["GET", "POST"])
def iniciar():
    """Muestra el formulario; si las credenciales coinciden, crea la sesión."""
    formulario = FormularioAcceso()
    if formulario.validate_on_submit():
        try:
            usuario = autenticar(formulario.nombre_usuario.data, formulario.contrasena.data)
        except CredencialesInvalidas as error:
            flash(str(error))
        else:
            login_user(usuario)
            destino = request.args.get("next")
            if not es_destino_local(destino):
                destino = url_for("web_productos.lista")
            return redirect(destino)
    return render_template("sesion/iniciar.html", formulario=formulario)


@bp.post("/cerrar-sesion")
@login_required
def cerrar():
    """Borra la sesión del usuario. Es POST para que un enlace no la cierre."""
    logout_user()
    flash("Sesión cerrada.")
    return redirect(url_for("web_productos.lista"))
