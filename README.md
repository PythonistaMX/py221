[![imagenes](img/pythonista.png)](https://pythonista.mx)

# py221 Introducción a desarrollo web con Flask

## Temario:

* Introducción a HTTP.
* El "¡Hola, mundo!" de Flask.
* Flask a detalle.
* Introducción a Jinja 2.
* El formato JSON en Flask.
* Ejemplos de JSON y Jinja 2.
* Gestión de formas.
* Funcionalidades de Flask.
* Funciones de error.
* Ejemplo: Una aplicación web simple.
* La extensión Flask_Bootstrap.
* Ejemplo: Un servidor de API REST.
* Ejemplo: Cliente del servidor API REST.
* La extensión Flask-SQLAlchemy.
* Ejemplo: Un servidor de API REST con SQLAlchemy.
* El shell de Flask.
* Control de acceso.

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
