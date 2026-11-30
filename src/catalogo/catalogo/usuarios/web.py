"""Página de administración de usuarios (solo rol «admin»)."""

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired

from catalogo.autenticacion.paso3_flask_login import rol_requerido
from catalogo.errores import DatosInvalidos
from catalogo.usuarios import servicios
from catalogo.usuarios.modelo import ADMIN, ROLES

bp = Blueprint("web_usuarios", __name__, url_prefix="/usuarios")

OBLIGATORIO = "Este campo es obligatorio."


class FormularioUsuario(FlaskForm):
    """Datos de un usuario nuevo."""

    nombre_usuario = StringField("Usuario", validators=[DataRequired(OBLIGATORIO)])
    contrasena = PasswordField("Contraseña", validators=[DataRequired(OBLIGATORIO)])
    rol = SelectField("Rol", choices=list(ROLES))
    enviar = SubmitField("Dar de alta")


@bp.route("/", methods=["GET", "POST"])
@rol_requerido(ADMIN)
def administrar():
    """Lista los usuarios y permite dar de alta uno nuevo."""
    formulario = FormularioUsuario()
    if formulario.validate_on_submit():
        try:
            servicios.crear(
                formulario.nombre_usuario.data, formulario.contrasena.data, formulario.rol.data
            )
        except DatosInvalidos as error:
            flash(str(error))
        else:
            flash("Usuario creado.")
            return redirect(url_for(".administrar"))
    return render_template(
        "usuarios/lista.html", usuarios=servicios.listar(), formulario=formulario
    )
