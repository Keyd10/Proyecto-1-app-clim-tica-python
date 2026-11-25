"""Comprueba que los datos de una medición climática sean válidos."""
from datetime import date

def validar_humedad(humedad):
    """Valida que la humedad esté entre 0 y 100."""
    return isinstance(humedad, (int, float)) and 0 <= humedad <= 100
def validar_lluvia(lluvia):
    """Valida que la lluvia sea un valor no negativo."""
    return isinstance(lluvia, (int, float)) and lluvia >= 0
def validar_viento(viento):
    """Valida que la velocidad del viento sea un valor no negativo."""
    return isinstance(viento, (int, float)) and viento >= 0
def validar_temperatura(temperatura):
    """Valida una temperatura entre -20 y 50 °C, ambos incluidos."""
    return isinstance(temperatura, (int, float)) and -20 <= temperatura <= 50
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