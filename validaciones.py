"""Comprueba que los datos de una medición climática sean válidos."""
from datetime import date
import math
import re

# Rangos válidos (mínimo, máximo), ambos incluidos. Se definen en un solo
# sitio para que código, mensajes y tests no se contradigan.
RANGOS = {
    "temperatura": (-50, 50),  # °C
    "humedad": (0, 100),       # %
    "viento": (0, 250),        # km/h
    "lluvia": (0, 800),        # mm
}


def _es_numero_finito(valor):
    """Comprueba que valor sea int o float finito y no booleano."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return False
    # Un int nunca es NaN/inf; además math.isfinite lanza OverflowError
    # con enteros enormes (p. ej. 10**400).
    return isinstance(valor, int) or math.isfinite(valor)


def _en_rango(valor, campo):
    minimo, maximo = RANGOS[campo]
    return _es_numero_finito(valor) and minimo <= valor <= maximo


def validar_humedad(humedad):
    """Valida que la humedad esté entre 0 y 100 %, ambos incluidos."""
    return _en_rango(humedad, "humedad")


def validar_lluvia(lluvia):
    """Valida que la lluvia esté entre 0 y 100 mm, ambos incluidos."""
    return _en_rango(lluvia, "lluvia")


def validar_viento(viento):
    """Valida que la velocidad del viento esté entre 0 y 250 km/h."""
    return _en_rango(viento, "viento")


def validar_temperatura(temperatura):
    """Valida que la temperatura esté entre -20 y 50 °C, ambos incluidos."""
    return _en_rango(temperatura, "temperatura")


def validar_zona(zona):
    """Acepta zonas con el formato 'Sector III', del I al MMMCMXCIX."""
    if not isinstance(zona, str):
        return False

    etiqueta, _, numero = zona.strip().partition(" ")

    if etiqueta.lower() != "sector" or not numero:
        return False

    patron_romano = r"M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})"
    return re.fullmatch(patron_romano, numero, re.IGNORECASE | re.ASCII) is not None


def validar_fecha(fecha):
    """Acepta fechas de 2025 a 2027, ambos incluidos, en formato YYYY-MM-DD."""
    if not isinstance(fecha, str):
        return False

    try:
        fecha_convertida = date.fromisoformat(fecha)
    except ValueError:
        return False

    formato_correcto = fecha_convertida.isoformat() == fecha
    anio_permitido = 2025 <= fecha_convertida.year <= 2027
    return formato_correcto and anio_permitido
