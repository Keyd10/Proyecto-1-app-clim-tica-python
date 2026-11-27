"""Comprueba que los datos de una medición climática sean válidos."""
from datetime import date
from math import isfinite

def validar_humedad(humedad):
    """Valida que la humedad esté entre 0 y 100."""
    return (
        isinstance(humedad, (int, float))
        and not isinstance(humedad, bool)
        and 0 <= humedad <= 100
    )
def validar_lluvia(lluvia):
    """Valida que la lluvia sea un valor no negativo."""
    return (
        isinstance(lluvia, (int, float))
        and not isinstance(lluvia, bool)
        and lluvia >= 0
        and (isinstance(lluvia, int) or isfinite(lluvia))
    )
def validar_viento(viento):
    """Valida que la velocidad del viento sea un valor no negativo."""
    return (
        isinstance(viento, (int, float))
        and not isinstance(viento, bool)
        and viento >= 0
        and (isinstance(viento, int) or isfinite(viento))
    )
def validar_temperatura(temperatura):
    """Valida una temperatura entre -20 y 50 °C, ambos incluidos."""
    return (
        isinstance(temperatura, (int, float))
        and not isinstance(temperatura, bool)
        and -20 <= temperatura <= 50
    )
def validar_zona(zona):
    """Valida que la zona geográfica no esté vacía."""
    return isinstance(zona, str) and len(zona.strip()) > 0
def validar_fecha(fecha):
    """Comprueba que la fecha exista y tenga el formato YYYY-MM-DD."""
    if not isinstance(fecha, str):
        return False

    try:
        return date.fromisoformat(fecha).isoformat() == fecha
    except ValueError:
        return False