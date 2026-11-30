"""Datos de ejemplo del catálogo (semilla) para clase y pruebas manuales.

Refacciones genéricas de un taller de bicicletas, sin marcas comerciales.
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
        "categoria": "transmisión",
        "precio": "420.00",
        "existencias": 12,
    },
    {
        "identificador": "LLA-001",
        "nombre": "Cámara de aire 29 pulgadas",
        "categoria": "llantas",
        "precio": "95.00",
        "existencias": 40,
    },
]
