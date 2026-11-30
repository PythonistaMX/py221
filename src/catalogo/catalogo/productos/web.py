"""Páginas web del catálogo con plantillas Jinja.

Quién puede qué (con la sesión de Flask-Login del paso 3):

- Ver el catálogo y cada refacción: público, sin iniciar sesión.
- Editar precio y existencias: roles «personal» y «admin».
- Dar de alta y descontinuar: solo «admin»; «personal» recibe 403.
"""

from decimal import Decimal

from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_wtf import FlaskForm
from wtforms import DecimalField, IntegerField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange

from catalogo.autenticacion.paso3_flask_login import rol_requerido
from catalogo.extensiones import db
from catalogo.productos import servicios
from catalogo.productos.modelo import CATEGORIAS, DatosInvalidos, Producto
from catalogo.usuarios.modelo import ADMIN, PERSONAL

bp = Blueprint("web_productos", __name__)

OBLIGATORIO = "Este campo es obligatorio."


class FormularioEdicion(FlaskForm):
    """Precio y existencias: lo único que edita el personal."""

    precio = DecimalField(
        "Precio",
        places=2,
        validators=[
            InputRequired(OBLIGATORIO),
            NumberRange(min=Decimal("0.01"), message="El precio debe ser mayor que cero."),
        ],
    )
    existencias = IntegerField(
        "Existencias",
        validators=[InputRequired(OBLIGATORIO), NumberRange(min=0, message="Debe ser 0 o mayor.")],
    )
    enviar = SubmitField("Guardar")


class FormularioAlta(FormularioEdicion):
    """Datos de una refacción nueva (solo admin)."""

    identificador = StringField(
        "Identificador", validators=[DataRequired(OBLIGATORIO), Length(max=20)]
    )
    nombre = StringField("Nombre", validators=[DataRequired(OBLIGATORIO), Length(max=120)])
    categoria = SelectField("Categoría", choices=list(CATEGORIAS))


class FormularioConfirmacion(FlaskForm):
    """Botón de confirmación; solo aporta la protección contra falsificación."""

    enviar = SubmitField("Descontinuar")


def buscar_o_404(producto_id: int) -> Producto:
    """Devuelve la refacción o responde 404 si no existe."""
    producto = db.session.get(Producto, producto_id)
    if producto is None:
        abort(404)
    return producto


@bp.get("/")
def lista():
    """Catálogo completo, público."""
    return render_template("productos/lista.html", productos=servicios.listar())


@bp.get("/productos/<int:producto_id>")
def detalle(producto_id: int):
    """Ficha de una refacción, pública."""
    return render_template(
        "productos/detalle.html",
        producto=buscar_o_404(producto_id),
        formulario=FormularioConfirmacion(),
    )


@bp.route("/productos/<int:producto_id>/editar", methods=["GET", "POST"])
@rol_requerido(PERSONAL, ADMIN)
def editar(producto_id: int):
    """Edita precio y existencias; si los datos no valen, repite el formulario."""
    producto = buscar_o_404(producto_id)
    formulario = FormularioEdicion(obj=producto)
    if formulario.validate_on_submit():
        try:
            servicios.actualizar_precio_y_existencias(
                producto,
                {"precio": formulario.precio.data, "existencias": formulario.existencias.data},
            )
        except DatosInvalidos as error:
            flash(str(error))
        else:
            flash("Cambios guardados.")
            return redirect(url_for(".detalle", producto_id=producto.id))
    return render_template("productos/editar.html", producto=producto, formulario=formulario)


@bp.route("/productos/nuevo", methods=["GET", "POST"])
@rol_requerido(ADMIN)
def nuevo():
    """Alta de una refacción (solo admin)."""
    formulario = FormularioAlta()
    if formulario.validate_on_submit():
        datos = {c: getattr(formulario, c).data for c in servicios.CAMPOS_DE_ALTA}
        try:
            producto = servicios.crear(datos)
        except DatosInvalidos as error:
            flash(str(error))
        else:
            return redirect(url_for(".detalle", producto_id=producto.id))
    return render_template("productos/nuevo.html", formulario=formulario)


@bp.post("/productos/<int:producto_id>/descontinuar")
@rol_requerido(ADMIN)
def descontinuar(producto_id: int):
    """Descontinúa una refacción (solo admin; el personal recibe 403)."""
    if not FormularioConfirmacion().validate_on_submit():
        abort(400)
    servicios.descontinuar(buscar_o_404(producto_id))
    flash("Refacción descontinuada.")
    return redirect(url_for(".detalle", producto_id=producto_id))
