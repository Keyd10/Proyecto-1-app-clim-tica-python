"""Detecta alertas de calor, viento y lluvia a partir de una medición."""

def hay_alerta_calor(temperatura, umbral):
    return temperatura > umbral

def hay_alerta_viento(velocidad_viento, umbral):
    return velocidad_viento > umbral

def hay_alerta_lluvia(precipitacion, umbral):
    return precipitacion > umbral