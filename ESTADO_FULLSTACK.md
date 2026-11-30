# Estado de Full Stack Dev · py221 · src/catalogo

Archivo de trabajo (no es material del curso). Clon local
`/workspace/cursos/py2xx-fullstack/py221`, rama `feat/app-221-2911`, base
`9b62ce4ac8176bbc29fee01b3a2f14d72256eecb` (`chore/modernizacion-2911` de DevSecOps). Sin push.

## Modelo y semilla

Commit estable para los cuadernos: `2d3031e1fdea8b0cfa28a678646be6c5e57116c1`
(autor y committer: Jose Luis Chiquete <josech@gmail.com>).

Caso: catálogo de refacciones de un taller de bicicletas.

- `src/catalogo/catalogo/productos/modelo.py`
  - Modelo `Producto`, tabla `productos`. Campos: `id` (entero, clave primaria),
    `identificador` (texto ≤ 20, único, p. ej. `FRE-001`), `nombre` (texto ≤ 120),
    `categoria` (texto ≤ 60), `estado` (texto, `Estado`, por omisión `activo`),
    `precio` (`Numeric(10, 2)` → `Decimal`, ≥ 0; en JSON viaja como texto `"189.00"`),
    `existencias` (entero ≥ 0).
  - Enumeración `Estado(StrEnum)`: `ACTIVO = "activo"`, `DESCONTINUADO = "descontinuado"`.
  - Validadores `leer_precio` y `leer_existencias` (lanzan `DatosInvalidos`); `Producto.como_dict()`.
- `src/catalogo/catalogo/usuarios/modelo.py`
  - Modelo `Usuario`, tabla `usuarios`. Campos: `id`, `nombre_usuario` (texto ≤ 40, único),
    `hash_contrasena` (texto ≤ 255; nunca la contraseña), `rol` (texto, `Rol`, por omisión `personal`),
    `activo` (lógico, por omisión `True`).
  - Enumeración `Rol(StrEnum)`: `PERSONAL = "personal"`, `ADMIN = "admin"`.
- `src/catalogo/catalogo/productos/semilla.py`
  - `EJEMPLOS`: 4 refacciones (`FRE-001` pastillas de freno de disco, `FRE-002` cable de freno,
    `TRA-001` cadena de 11 velocidades, `LLA-001` cámara de aire 29 pulgadas), categorías
    `frenos`, `transmisión`, `llantas`. Se cargan con `flask --app catalogo cargar-ejemplos`.
- `src/catalogo/catalogo/errores.py`: `DatosInvalidos`.
- `src/catalogo/catalogo/extensiones.py`: `db` (Flask-SQLAlchemy con `DeclarativeBase`), `gestor_de_acceso` (Flask-Login), `csrf`.

Modelo de autorización: lectura pública del catálogo; «personal» edita `precio` y `existencias`;
solo «admin» descontinúa (`estado = descontinuado`), da de alta refacciones y administra usuarios.
Personal que intenta una acción de admin → 403.

## Hecho (primer lote, 29-nov-2026)

Commits sobre `9b62ce4`, todos locales:

- `2d3031e` modelo Producto y Usuario, enumeraciones Estado y Rol, semilla.
- `ca1c49f` formato con ruff del modelo y la semilla (sin cambios de campos).
- `0f3acfc` autenticación pasos 0 a 5 (`catalogo/autenticacion/`).
- `c74c0cd` API con `MethodView`, páginas Jinja (sin marco CSS) y CLI.
- `a244244` cliente httpx con inyección del `Client`.
- `4bfc7dc` pruebas (101 nuevas); `pytest.ini` recolecta `src/catalogo/tests`; PyJWT 2.15.1 y httpx 0.29.0 en `requirements.txt`.
- `6203a74` README, `.env.example` del proyecto y diagramas mermaid (`docs/autenticacion.md`).

Verificación: `pytest` 151 pasan (50 previas + 101 nuevas) en Python 3.13.18 y 3.15.2, con
venv limpio desde `requirements.txt`; las 101 nuevas pasan también con `-W error`. ruff limpio.
gitleaks sobre `9b62ce4..HEAD` y sobre el árbol: sin hallazgos (los 7 del historial antiguo son
previos a la base).

## Pendiente

- Revisión de Experto docente (nombres, docstrings, pruebas que se mostrarán en cuadernos).
- DevSecOps: confirmar los cambios en `pytest.ini` y `requirements.txt` (archivos suyos);
  `.env.example` raíz podría sumar `FLASK_JWT_SECRET_KEY` y `CATALOGO_ENTORNO`; python-dotenv no
  está fijado (el README carga `.env` con `source`).
- Retirar o archivar las muestras viejas de `src/` (abc_alumnos, estructura-flask, proyecto-*) cuando
  se aprueben los cuadernos; no se tocaron.
- Sin push, sin PR: cualquier publicación pasa por Jefe de gabinete.
