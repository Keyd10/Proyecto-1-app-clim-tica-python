"""Comprueba que los datos de una medición climática sean válidos."""

from datetime import date


def _validar_rango(valor, minimo, maximo):
    """Comprueba el tipo y el intervalo cerrado de una medición."""
    # La comparación también excluye NaN y los infinitos.
    return (
        isinstance(valor, (int, float))
        and not isinstance(valor, bool)
        and minimo <= valor <= maximo
    )


def validar_humedad(humedad):
    """Acepta humedad entre 0 y 100 %, ambos incluidos."""
    return _validar_rango(humedad, 0, 100)


def validar_lluvia(lluvia):
    """Acepta entre 0 y 100 mm de lluvia, ambos incluidos."""
    return _validar_rango(lluvia, 0, 100)


def validar_viento(viento):
    """Acepta viento entre 0 y 250 km/h, ambos incluidos."""
    return _validar_rango(viento, 0, 250)


def validar_temperatura(temperatura):
    """Acepta temperaturas entre -20 y 50 °C, ambos incluidos."""
    return _validar_rango(temperatura, -20, 50)


def validar_zona(zona):
    """Valida que la zona geográfica no esté vacía."""
    return isinstance(zona, str) and bool(zona.strip())


def validar_fecha(fecha):
    """Comprueba que la fecha exista y tenga el formato YYYY-MM-DD."""
    if not isinstance(fecha, str):
        return False

    try:
        return date.fromisoformat(fecha).isoformat() == fecha
    except ValueError:
        return False
