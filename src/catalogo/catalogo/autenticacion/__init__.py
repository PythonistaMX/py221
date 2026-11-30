"""Autenticación paso a paso, en el orden en que se enseña.

- ``paso0_autenticar_y_autorizar``: la diferencia entre autenticar
  («¿quién eres?») y autorizar («¿puedes hacer esto?»), sin seguridad real.
- ``paso1_sesion_y_cookie``: qué es una sesión y cómo viaja en una cookie.
- ``paso2_hash``: guardar el hash de la contraseña, nunca la contraseña.
- ``paso3_flask_login``: iniciar sesión y proteger vistas con Flask-Login.
- ``paso4_token_de_acceso``: emitir y verificar un token de acceso con
  formato JWT (JSON Web Token, token web en formato JSON).
- ``paso5_oauth2``: pedir el token de acceso con el flujo de contraseña de
  OAuth 2.0 y proteger la API con él.
"""
