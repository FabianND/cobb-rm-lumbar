import os
from pathlib import Path
import pytest

RAIZ = Path(__file__).resolve().parents[1]
# Las tablas públicas de salidas/ están en el repositorio; en Colab se puede apuntar a la copia de Drive con COBB_SALIDAS
SALIDAS = Path(os.environ.get("COBB_SALIDAS", RAIZ / "salidas"))


def ruta_salidas(*partes):
    "Archivo público de salidas/; la prueba se omite si no está (p. ej. al instalar el módulo fuera del repositorio)."
    ruta = SALIDAS.joinpath(*partes)
    if not ruta.exists():
        pytest.skip(f"No está {ruta}")
    return ruta
