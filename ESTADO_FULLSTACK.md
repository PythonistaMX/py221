# Estado de Full Stack Dev · py221 · src/catalogo

Archivo de trabajo (no es material del curso). Clon local
`/workspace/cursos/py2xx-fullstack/py221`, rama `feat/app-221-2911`, base
`9b62ce4ac8176bbc29fee01b3a2f14d72256eecb` (`chore/modernizacion-2911` de DevSecOps). Sin push.

## Modelo y semilla

Commit estable vigente para los cuadernos: `80ca647fddfcffe05de8ab4dbaa5356eebbae6ab`
(autor y committer: Jose Luis Chiquete <josech@gmail.com>). Alinea el modelo con la
actualización 2. Sustituye a `2d3031e1fdea8b0cfa28a678646be6c5e57116c1` (campos anteriores:
categoría libre y estados activo/descontinuado).

Caso: catálogo de refacciones de un taller de bicicletas.

- `src/catalogo/catalogo/productos/modelo.py`
  - Modelo `Producto`, tabla `productos`. Campos: `id` (entero, clave primaria),
    `identificador` (texto ≤ 20, único; prefijo por categoría `FRE-`, `TRA-`, `RUE-`, `ILU-`),
    `nombre` (texto ≤ 120), `categoria` (texto, `Categoria`), `estado` (texto, `Estado`),
    `precio` (`Numeric(10, 2)` → `Decimal`, estrictamente > 0; en JSON viaja como texto `"189.00"`),
    `existencias` (entero ≥ 0).
  - `Categoria(StrEnum)`: `frenos`, `transmision`, `ruedas`, `iluminacion`.
  - `Estado(StrEnum)`: `disponible`, `agotado`, `descontinuado`.
  - Regla del estado (`estado_segun_existencias`): `disponible`/`agotado` se calculan de las
    existencias al dar de alta y cada vez que cambian (0 → agotado; ≥ 1 → disponible);
    `descontinuado` lo fija solo el admin y es definitivo.
  - Validadores `leer_precio` («El precio debe ser mayor que cero.»), `leer_existencias`,
    `leer_categoria` (lanzan `DatosInvalidos`); `Producto.como_dict()`.
- `src/catalogo/catalogo/usuarios/modelo.py`
  - Modelo `Usuario`, tabla `usuarios`. Campos: `id`, `nombre_usuario` (texto ≤ 40, único),
    `hash_contrasena` (texto ≤ 255; nunca la contraseña), `rol` (texto, `Rol`, por omisión `personal`),
    `activo` (lógico, por omisión `True`).
  - `Rol(StrEnum)`: `personal`, `admin`.
- `src/catalogo/catalogo/productos/semilla.py`
  - `EJEMPLOS`: 6 refacciones. `FRE-001` pastillas de freno de disco, `FRE-002` cable de freno
    (frenos); `TRA-001` cadena de 11 velocidades (transmision); `RUE-001` cámara de aire
    29 pulgadas (ruedas); `ILU-001` luz delantera recargable, `ILU-002` luz trasera roja con
    0 existencias → agotado (iluminacion). Se cargan con `flask --app catalogo cargar-ejemplos`.
- `src/catalogo/catalogo/productos/servicios.py`: `crear`, `actualizar_precio_y_existencias`,
  `descontinuar`, `listar` (filtros `categoria` y `estado` validados).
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
- `4255433` este archivo de estado.
- `80ca647` Producto según la actualización 2 (categorías, estados, precio > 0) y 29 pruebas nuevas.

- Siguiente commit (sobre `e13ed35`): vida del token de acceso configurable con
  `FLASK_JWT_DURACION_SEGUNDOS` (entero > 0, por omisión 900; si no es válido, la app no arranca
  y nombra la variable). Reloj sustituible `paso4_token_de_acceso.ahora_utc` para probar el
  vencimiento sin esperar. Documentado en `.env.example` y README. 8 pruebas nuevas.

Verificación: `pytest` 188 pasan (50 previas + 138 de `src/catalogo`) en Python 3.13.18 y 3.15.2, con
venv limpio desde `requirements.txt`; las 138 del catálogo pasan también con `-W error`. ruff limpio.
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
