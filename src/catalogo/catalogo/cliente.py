"""Cliente de la API del catálogo con httpx.

El cliente recibe un ``httpx.Client`` ya creado en lugar de crearlo él
mismo (inyección de dependencias). Así, en una clase se le pasa un cliente
que apunta al servidor real, y en las pruebas uno con
``httpx.MockTransport`` que responde sin red.
"""

import httpx


class ErrorDelCatalogo(Exception):
    """La API respondió con un error; el mensaje trae el código y el motivo."""


class ClienteCatalogo:
    """Operaciones del catálogo vistas desde otro programa."""

    def __init__(self, http: httpx.Client):
        """Guarda el ``httpx.Client`` (con su ``base_url``) que se usará."""
        self.http = http
        self.token: str | None = None

    def _revisar(self, respuesta: httpx.Response) -> httpx.Response:
        """Lanza ``ErrorDelCatalogo`` si la respuesta no es exitosa."""
        if respuesta.is_error:
            cuerpo = (
                respuesta.json()
                if respuesta.headers.get("content-type", "").startswith("application/json")
                else {}
            )
            motivo = (
                cuerpo.get("error_description") or cuerpo.get("error") or respuesta.reason_phrase
            )
            raise ErrorDelCatalogo(f"{respuesta.status_code}: {motivo}")
        return respuesta

    def iniciar_sesion(self, usuario: str, contrasena: str) -> None:
        """Pide un token de acceso con el flujo de contraseña y lo guarda."""
        respuesta = self.http.post(
            "/api/token",
            data={"grant_type": "password", "username": usuario, "password": contrasena},
        )
        self.token = self._revisar(respuesta).json()["access_token"]

    def _encabezados(self) -> dict:
        """Encabezado ``Authorization`` si ya hay token de acceso."""
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def listar(self, categoria: str | None = None) -> list[dict]:
        """Devuelve el catálogo (no requiere token)."""
        parametros = {"categoria": categoria} if categoria else None
        return self._revisar(self.http.get("/api/productos", params=parametros)).json()

    def actualizar_existencias(self, producto_id: int, existencias: int) -> dict:
        """Cambia las existencias de una refacción (requiere token)."""
        respuesta = self.http.patch(
            f"/api/productos/{producto_id}",
            json={"existencias": existencias},
            headers=self._encabezados(),
        )
        return self._revisar(respuesta).json()
