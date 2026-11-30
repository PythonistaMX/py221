# Catálogo de refacciones (py221 · Flask 3)

Aplicación de ejemplo del curso *Introducción a desarrollo web con Flask*:
el catálogo de refacciones de un taller de bicicletas. Cada refacción tiene:

| Campo | Tipo y regla |
|---|---|
| `identificador` | Texto único; el prefijo indica la categoría (`FRE-`, `TRA-`, `RUE-`, `ILU-`) |
| `nombre` | Texto |
| `categoria` | Una de `frenos`, `transmision`, `ruedas`, `iluminacion` |
| `estado` | Uno de `disponible`, `agotado`, `descontinuado` |
| `precio` | Decimal mayor que cero; en JSON viaja como texto (`"189.00"`) |
| `existencias` | Entero mayor o igual a cero |

Regla del estado: `disponible` y `agotado` se calculan solos a partir de las
existencias (0 es `agotado`; 1 o más, `disponible`) cada vez que cambian.
`descontinuado` es una decisión explícita del rol `admin` y es definitiva.

- Consultar el catálogo es público.
- El rol `personal` edita precio y existencias.
- Solo el rol `admin` da de alta, descontinúa y administra usuarios.

## Qué enseña

| Cuaderno | Dónde está en el código |
|---|---|
| 03 Plantillas Jinja | `catalogo/templates/` (sin marco CSS) |
| 05 Formularios | `FlaskForm` en `productos/web.py`, `usuarios/web.py`, `autenticacion/paso3_flask_login.py` |
| 06 API con `MethodView` | `productos/api.py`, `usuarios/api.py` |
| 07 Flask-SQLAlchemy 3 | `extensiones.py`, `productos/modelo.py`, `usuarios/modelo.py` |
| 08 API con persistencia | `productos/servicios.py` |
| 09 Blueprints, configuración y CLI | `__init__.py` (`create_app`), `config.py`, `cli.py` |
| 10 Autenticación y Flask-Login | `autenticacion/paso0_*` a `paso3_*` |
| 11 Tokens, JWT y OAuth 2.0 | `autenticacion/paso4_*`, `paso5_*`, `cliente.py` (httpx) |
| 12 Pruebas | `tests/` |

Los diagramas de autenticación están en [`docs/autenticacion.md`](docs/autenticacion.md).

## Ejecutar en local

Desde esta carpeta (`src/catalogo`), con las dependencias del
`requirements.txt` de la raíz del repositorio instaladas:

```bash
cp .env.example .env        # rellena las dos claves; .env no se versiona
set -a; source .env; set +a  # carga las variables en la terminal
flask --app catalogo cargar-ejemplos
flask --app catalogo crear-usuario ana --rol admin
flask --app catalogo crear-usuario beto --rol personal
flask --app catalogo run --debug
```

Sin `FLASK_SECRET_KEY` o `FLASK_JWT_SECRET_KEY`, la aplicación no arranca y
dice qué variable falta. La base SQLite queda en `instance/catalogo.db`.

### Cuánto dura el token de acceso

`FLASK_JWT_DURACION_SEGUNDOS` fija cuántos segundos vive un token de acceso
antes de vencer. Si no la defines, vale 900 (15 minutos). Debe ser un número
entero mayor que cero; con otro valor (`0`, `-5`, `quince`) la aplicación no
arranca y el mensaje nombra la variable.

Para la clase: bájalo a 5 para ver expirar el token. Pide un token, espera
unos segundos y vuelve a usarlo; la API responde 401 con «El token de acceso
venció; pide uno nuevo.».

```bash
export FLASK_JWT_DURACION_SEGUNDOS=5
```

## API

| Método y ruta | Quién | Respuesta |
|---|---|---|
| `POST /api/token` (formulario: `grant_type=password`, `username`, `password`) | cualquiera con credenciales | token de acceso |
| `GET /api/productos` (`?categoria=`, `?estado=`; valores no válidos dan 400) | público | lista |
| `GET /api/productos/<id>` | público | refacción |
| `POST /api/productos` | ámbito `catalogo:administrar` (admin) | 201 |
| `PATCH /api/productos/<id>` (solo `precio`, `existencias`) | ámbito `catalogo:editar` (personal y admin) | refacción |
| `DELETE /api/productos/<id>` (descontinúa, no borra) | ámbito `catalogo:administrar` (admin) | refacción |
| `GET`, `POST /api/usuarios` | ámbito `usuarios:administrar` (admin) | usuarios |

## Pruebas

Desde la raíz del repositorio: `python -m pytest -q`. Las pruebas usan
SQLite en memoria, claves de prueba y ningún acceso a la red.

Licencia: MIT (código).
