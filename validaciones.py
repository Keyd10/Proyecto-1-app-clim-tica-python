"""Comprueba que los datos de una medición climática sean válidos."""
from datetime import date
from math import isfinite
import json
from pathlib import Path

# Cargar las zonas de Madrid desde el archivo JSON

ARCHIVO_ZONAS = Path(__file__).parent / "zonas_madrid.json"


def cargar_zonas():
    """Carga las zonas geográficas desde el archivo JSON."""
    try:
        with open(ARCHIVO_ZONAS, "r", encoding="utf-8") as archivo:
            contenido = json.load(archivo)

        return contenido["zonas"]

    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        print("Error: no se ha podido cargar el archivo de zonas.")
        return []

min_temp = -50
max_temp = 60   
min_humedad = 0
max_humedad = 100   
min_viento = 0
max_viento = 300    
min_lluvia = 0  
max_lluvia = 1000

ZONAS = cargar_zonas()

def validar_humedad(humedad):
    """Valida que la humedad esté entre 0 y 100."""
    return (
        isinstance(humedad, (int, float))
        and not isinstance(humedad, bool)
        and min_humedad <= humedad <= max_humedad
    )
def validar_lluvia(lluvia):
    """Valida que la lluvia sea un valor no negativo."""
    return (
        isinstance(lluvia, (int, float))
        and not isinstance(lluvia, bool)
        and lluvia >= min_lluvia
        and (isinstance(lluvia, int) or isfinite(lluvia))
    )
def validar_viento(viento):
    """Valida que la velocidad del viento sea un valor no negativo."""
    return (
        isinstance(viento, (int, float))
        and not isinstance(viento, bool)
        and viento >= min_viento
        and (isinstance(viento, int) or isfinite(viento))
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
    """Comprueba que la zona introducida pertenece a las 7 zonas de Madrid."""
    return (isinstance(zona, str) and len(zona.strip()) > 0
           and zona.strip().casefold() in [
        nombre.casefold() for nombre in ZONAS
    ])
    
def validar_fecha(fecha):
    """Comprueba que la fecha exista y tenga el formato YYYY-MM-DD."""
    if not isinstance(fecha, str):
        return False

    try:
        return date.fromisoformat(fecha).isoformat() == fecha
    except ValueError:
        return False