# Autenticación y autorización en el catálogo

Diagramas de los flujos que implementa `src/catalogo`, en el orden del curso
(cuadernos 10 y 11). Son diagramas mermaid: todo el texto es texto, no hay
imágenes. Los nombres coinciden con el guion: autenticar, autorizar, sesión,
cookie, hash y token de acceso.

## Quién puede qué

| Acción | Sin sesión | personal | admin |
|---|---|---|---|
| Consultar el catálogo y cada refacción | Sí | Sí | Sí |
| Editar precio y existencias | 401 o ir a iniciar sesión | Sí | Sí |
| Dar de alta una refacción | 401 o ir a iniciar sesión | 403 | Sí |
| Descontinuar una refacción | 401 o ir a iniciar sesión | 403 | Sí |
| Administrar usuarios | 401 o ir a iniciar sesión | 403 | Sí |

En las páginas web, quien no inició sesión es enviado al formulario de inicio
de sesión (comportamiento de Flask-Login). En la API, recibe 401.

## Paso 0 · Autenticar frente a autorizar (D1)

Módulo `catalogo/autenticacion/paso0_autenticar_y_autorizar.py`, ruta
`POST /paso0/descontinuar`. La identidad llega en un encabezado que cualquiera
puede escribir: solo sirve para separar las dos preguntas.

```mermaid
flowchart TD
  P[Petición para descontinuar una refacción] --> A{¿Sabemos quién la hace?}
  A -->|No| U[401 no autenticado]
  A -->|Sí| Z{¿Tiene el rol admin?}
  Z -->|No, es personal| F[403 no autorizado]
  Z -->|Sí| OK[200 se descontinúa]
```

## Paso 1 · Sesión y cookie (D2)

Módulo `paso1_sesion_y_cookie.py`. En Flask, la sesión viaja dentro de la
cookie, firmada con `SECRET_KEY`; el servidor no guarda nada, pero detecta
cualquier cambio porque la firma deja de coincidir.

```mermaid
sequenceDiagram
  participant N as Navegador
  participant S as Servidor Flask
  N->>S: GET /paso1/visitas sin cookie
  S->>S: Crea la sesión con visitas igual a 1 y la firma
  S->>N: Set-Cookie session con datos y firma
  N->>S: GET /paso1/visitas con Cookie session
  S->>S: Verifica la firma y lee la sesión
  S->>N: visitas igual a 2
  N->>S: Petición con la cookie alterada
  S->>S: La firma no coincide y se descarta
  S->>N: visitas igual a 1, como un navegador nuevo
```

## Paso 2 · Hash de la contraseña (D3)

Módulo `paso2_hash.py`. Se guarda el hash con sal; al iniciar sesión se
calcula de nuevo con la misma sal y se compara.

```mermaid
flowchart LR
  subgraph alta[Alta del usuario]
    P1[Contraseña] --> H[Hash con sal aleatoria, scrypt]
    H --> G[Se guarda solo el hash]
  end
  subgraph acceso[Inicio de sesión]
    P2[Contraseña presentada] --> V[Hash con la misma sal]
    V --> R{¿Coincide con el guardado?}
    R -->|Sí| OK[Autenticado]
    R -->|No| X[Usuario o contraseña incorrectos]
  end
```

## Paso 3 · Iniciar sesión con Flask-Login

Módulo `paso3_flask_login.py`. Une los pasos 1 y 2 y protege las vistas.

```mermaid
sequenceDiagram
  participant N as Navegador
  participant S as Servidor Flask
  participant B as Base de datos
  N->>S: POST /iniciar-sesion con usuario y contraseña
  S->>B: Busca al usuario
  B->>S: Hash guardado y rol
  S->>S: Verifica la contraseña contra el hash
  S->>N: Redirección y Set-Cookie con el identificador del usuario
  N->>S: POST /productos/1/descontinuar con Cookie
  S->>S: Recupera al usuario desde la sesión
  alt rol admin
    S->>N: Refacción descontinuada
  else rol personal
    S->>N: 403 no autorizado
  end
```

## Paso 4 · Emitir y verificar el token de acceso JWT (D5)

Módulo `paso4_token_de_acceso.py`. JWT significa JSON Web Token. La firma usa
`JWT_SECRET_KEY` con HS256. El token vence a los 15 minutos por omisión;
`FLASK_JWT_DURACION_SEGUNDOS` cambia ese tiempo (en clase, 5 segundos).

```mermaid
flowchart TD
  E[Emisión: sub, scope, iss, iat y exp] --> F[Firma HS256 con JWT_SECRET_KEY]
  F --> T[Token de acceso]
  T --> C[El cliente lo envía en Authorization Bearer]
  C --> V{¿Firma válida?}
  V -->|No| X1[401 firma no válida]
  V -->|Sí| I{¿Emisor correcto y no vencido?}
  I -->|No| X2[401 token vencido u otro emisor]
  I -->|Sí| A{¿El ámbito cubre la operación?}
  A -->|No| F3[403 insufficient_scope]
  A -->|Sí| OK[Recurso]
```

Ámbitos por rol: personal recibe `catalogo:editar`; admin recibe además
`catalogo:administrar` y `usuarios:administrar`.

## Paso 5 · OAuth 2.0 con flujo de contraseña (D6)

Módulo `paso5_oauth2.py`, ruta `POST /api/token`. Aquí el autorizador y el
recurso son la misma aplicación.

```mermaid
sequenceDiagram
  participant U as Personal del taller
  participant C as Script cliente con httpx
  participant A as POST /api/token
  participant R as PATCH /api/productos/1
  U->>C: Usuario y contraseña
  C->>A: grant_type password, username y password
  A->>A: Verifica la contraseña contra el hash
  A->>C: access_token, token_type Bearer y expires_in
  C->>R: Authorization Bearer y el token de acceso
  R->>R: Verifica firma, emisor, caducidad y ámbito
  R->>C: Refacción con las existencias nuevas
```

El token opaco del diagrama D4 del temario se explica en el cuaderno; el
código del catálogo usa directamente JWT.
