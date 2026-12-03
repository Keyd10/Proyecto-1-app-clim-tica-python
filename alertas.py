"""Detecta alertas de calor, viento y lluvia a partir de una medición."""

def hay_alerta_calor(temperatura, umbral):
    return temperatura > umbral

def hay_alerta_viento(velocidad_viento, umbral):
    return velocidad_viento > umbral

def hay_alerta_lluvia(precipitacion, umbral):
    return precipitacion > umbral


# Campo, umbral de aviso, detector y nombre de la alerta.
REGLAS_ALERTA = (
    ("temperatura", 35, hay_alerta_calor, "Calor"),
    ("viento", 70, hay_alerta_viento, "Viento"),
    ("lluvia", 30, hay_alerta_lluvia, "Lluvia"),
)


def evaluar_alertas(registro):
    """Devuelve las alertas activas para las mediciones disponibles."""
    activas = []
    for campo, umbral, detectar, aviso in REGLAS_ALERTA:
        valor = registro.get(campo)
        if isinstance(valor, (int, float)) and detectar(valor, umbral):
            activas.append(aviso)
    return activas
