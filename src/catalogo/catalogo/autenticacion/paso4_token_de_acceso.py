"""Paso 4: emitir y verificar un token de acceso con formato JWT.

Un token de acceso es una credencial temporal que el cliente envía en cada
petición, en el encabezado ``Authorization: Bearer <token>``, en lugar de
una cookie. Sirve para clientes que no son navegadores (scripts, otras
aplicaciones).

JWT (JSON Web Token) es un formato de token con tres partes separadas por
puntos: encabezado, carga útil (los datos, llamados *claims*) y firma. La
carga útil se puede leer sin la clave: no se guarda nada secreto en ella.
La firma, calculada con ``JWT_SECRET_KEY``, demuestra que nadie la cambió.

Usamos PyJWT con el algoritmo HS256: HMAC (Hash-based Message Authentication
Code, código de autenticación basado en un hash) con SHA-256 (Secure Hash
Algorithm, de 256 bits). Es una firma con una clave compartida. Al verificar se fija la lista de algoritmos aceptados
para que un token no pueda elegir uno más débil.

Claims que usamos: ``sub`` (de quién es), ``scope`` (sus ámbitos: qué
puede hacer), ``iss`` (quién lo emitió), ``iat`` (cuándo) y ``exp``
(cuándo vence).
"""

from datetime import UTC, datetime, timedelta

import jwt
from flask import current_app

from catalogo.usuarios.modelo import ADMIN, PERSONAL, Usuario

ALGORITMO = "HS256"

# Ámbitos (permisos) que recibe cada rol en su token de acceso.
EDITAR = "catalogo:editar"
ADMINISTRAR_CATALOGO = "catalogo:administrar"
ADMINISTRAR_USUARIOS = "usuarios:administrar"
AMBITOS_POR_ROL = {
    PERSONAL: (EDITAR,),
    ADMIN: (EDITAR, ADMINISTRAR_CATALOGO, ADMINISTRAR_USUARIOS),
}


class TokenInvalido(Exception):
    """El token de acceso no sirve: vencido, alterado o mal formado."""


def emitir_token(
    sujeto: str,
    ambitos: list[str],
    *,
    clave: str,
    emisor: str,
    duracion: timedelta,
    ahora: datetime | None = None,
) -> str:
    """Crea y firma un token de acceso que vence después de ``duracion``.

    ``ahora`` permite fijar el reloj en las pruebas. Si la clave está vacía,
    lanza ``ValueError``: firmar sin clave no protege nada.
    """
    if not clave:
        raise ValueError("Falta la clave para firmar el token de acceso.")
    momento = ahora or datetime.now(UTC)
    carga = {
        "sub": sujeto,
        "scope": " ".join(ambitos),
        "iss": emisor,
        "iat": momento,
        "exp": momento + duracion,
    }
    return jwt.encode(carga, clave, algorithm=ALGORITMO)


def verificar_token(token: str, *, clave: str, emisor: str) -> dict:
    """Comprueba firma, emisor y vencimiento, y devuelve la carga útil.

    Si algo falla, lanza ``TokenInvalido`` con un mensaje claro: token
    vencido, firma inválida, emisor distinto o token mal formado.
    """
    try:
        return jwt.decode(
            token,
            clave,
            algorithms=[ALGORITMO],
            issuer=emisor,
            options={"require": ["sub", "exp", "iat", "iss"]},
        )
    except jwt.ExpiredSignatureError:
        raise TokenInvalido("El token de acceso venció; pide uno nuevo.") from None
    except jwt.InvalidSignatureError:
        raise TokenInvalido("La firma del token de acceso no es válida.") from None
    except jwt.InvalidIssuerError:
        raise TokenInvalido("El token de acceso lo emitió otro servidor.") from None
    except jwt.InvalidTokenError:
        raise TokenInvalido("El token de acceso está mal formado.") from None


def emitir_token_para(usuario: Usuario, ambitos_pedidos: list[str] | None = None) -> str:
    """Emite el token de acceso de un usuario con la configuración de la app.

    El token lleva los ámbitos del rol; si el cliente pide menos, se
    entregan solo esos (nunca más de los que el rol permite).
    """
    permitidos = AMBITOS_POR_ROL[usuario.rol]
    ambitos = [a for a in permitidos if ambitos_pedidos is None or a in ambitos_pedidos]
    configuracion = current_app.config
    return emitir_token(
        str(usuario.id),
        ambitos,
        clave=configuracion["JWT_SECRET_KEY"],
        emisor=configuracion["JWT_EMISOR"],
        duracion=configuracion["JWT_DURACION"],
    )


def verificar_token_de_la_app(token: str) -> dict:
    """Verifica un token de acceso con la clave y el emisor de la app."""
    configuracion = current_app.config
    return verificar_token(
        token, clave=configuracion["JWT_SECRET_KEY"], emisor=configuracion["JWT_EMISOR"]
    )
