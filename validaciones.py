"""Comprueba que los datos de una medición climática sean válidos."""
from datetime import date

min_temp = -50
max_temp = 60   
min_humedad = 0
max_humedad = 100   
min_viento = 0
max_viento = 300    
min_lluvia = 0  
max_lluvia = 1000

def validar_humedad(humedad):
    """Valida que la humedad esté entre 0 y 100."""
    return (
        isinstance(humedad, (int, float))
        and not isinstance(humedad, bool)
        and min_humedad <= humedad <= max_humedad
    )
def validar_lluvia(lluvia):
    """Acepta entre 0 y 100 mm de lluvia por registro, ambos incluidos."""
    return (
        isinstance(lluvia, (int, float))
        and not isinstance(lluvia, bool)
        and 0 <= lluvia <= 100
    )


def validar_viento(viento):
    """Acepta velocidades de viento entre 0 y 250 km/h, ambos incluidos."""
    return (
        isinstance(viento, (int, float))
        and not isinstance(viento, bool)
        and 0 <= viento <= 250
    )
def validar_temperatura(temperatura):
    """Valida una temperatura entre -20 y 50 °C, ambos incluidos."""
    return (
        isinstance(temperatura, (int, float))
        and not isinstance(temperatura, bool)
        and min_temp <= temperatura <= max_temp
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