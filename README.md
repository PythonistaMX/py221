[![imagenes](img/pythonista.png)](https://pythonista.mx)

# py221 Introducción a desarrollo web con Flask

## Temario

El curso vigente se recorre en estos cuadernos, en este orden:

1. [Introducción a HTTP](01_introduccion_a_http.ipynb)
2. [Primera aplicación Flask y reglas de URL](02_primera_aplicacion_flask_y_reglas_de_url.ipynb)
3. [Plantillas Jinja](03_plantillas_jinja.ipynb)
4. [JSON con Flask](04_json_con_flask.ipynb)
5. [Formularios, petición, redirección y errores](05_formularios_peticion_redireccion_y_errores.ipynb)
6. [API REST con MethodView](06_api_rest_con_methodview.ipynb)
7. [Flask-SQLAlchemy 3](07_flask_sqlalchemy.ipynb)
8. [API con persistencia](08_api_con_persistencia.ipynb)
9. [Blueprints, configuración y CLI](09_blueprints_configuracion_y_cli.ipynb)
10. [Autenticación desde cero y Flask-Login](10_autenticacion_desde_cero_y_flask_login.ipynb)
11. [Tokens, JWT y OAuth 2.0](11_tokens_jwt_y_oauth2.ipynb)
12. [Pruebas](12_pruebas.ipynb)

Los cuadernos de la versión anterior están en [legado/](legado/) y no forman parte del curso vigente.

## Entorno de trabajo

El curso se practica en un [contenedor de desarrollo](https://containers.dev/) (`.devcontainer/`) o en GitHub Codespaces, con Python 3.15 y las dependencias fijadas en `requirements.txt`. La integración continua ejecuta pytest en Python 3.13, 3.14 y 3.15.

Para trabajo local sin contenedor:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Las claves de Flask (`FLASK_SECRET_KEY`, `SECURITY_PASSWORD_SALT`) y las contraseñas de base de datos no se versionan. Copia `.env.example` a `.env` para el trabajo local.

## Descarga de los apuntes.

Para descargar los apuntes ejecute el siguiente comando:
```
git clone https://github.com/PythonistaMX/py221.git
```

<p style="text-align: center"><a rel="license" href="http://creativecommons.org/licenses/by/4.0/"><img alt="Licencia Creative Commons" style="border-width:0" src="https://i.creativecommons.org/l/by/4.0/80x15.png" /></a><br />Esta obra está bajo una <a rel="license" href="http://creativecommons.org/licenses/by/4.0/">Licencia Creative Commons Atribución 4.0 Internacional</a>.</p>
<p style="text-align: center">&copy; José Luis Chiquete Valdivieso. 2019.</p>
