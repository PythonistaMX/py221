"""Datos de ejemplo del catálogo (semilla) para clase y pruebas manuales.

Refacciones genéricas de un taller de bicicletas, sin marcas comerciales.
Cubren las cuatro categorías y los dos estados que salen de las existencias:
``ILU-002`` tiene 0 existencias, así que se carga como «agotado». El estado
no se escribe aquí: lo calcula ``servicios.crear``.

El prefijo del identificador indica la categoría: FRE (frenos),
TRA (transmision), RUE (ruedas) e ILU (iluminacion).

Se cargan con ``flask --app catalogo cargar-ejemplos``.
"""

EJEMPLOS = [
    {
        "identificador": "FRE-001",
        "nombre": "Pastillas de freno de disco",
        "categoria": "frenos",
        "precio": "189.00",
        "existencias": 24,
    },
    {
        "identificador": "FRE-002",
        "nombre": "Cable de freno de acero",
        "categoria": "frenos",
        "precio": "45.50",
        "existencias": 60,
    },
    {
        "identificador": "TRA-001",
        "nombre": "Cadena de 11 velocidades",
        "categoria": "transmision",
        "precio": "420.00",
        "existencias": 12,
    },
    {
        "identificador": "RUE-001",
        "nombre": "Cámara de aire 29 pulgadas",
        "categoria": "ruedas",
        "precio": "95.00",
        "existencias": 40,
    },
    {
        "identificador": "ILU-001",
        "nombre": "Luz delantera recargable",
        "categoria": "iluminacion",
        "precio": "310.00",
        "existencias": 8,
    },
    {
        "identificador": "ILU-002",
        "nombre": "Luz trasera roja",
        "categoria": "iluminacion",
        "precio": "150.00",
        "existencias": 0,
    },
]
