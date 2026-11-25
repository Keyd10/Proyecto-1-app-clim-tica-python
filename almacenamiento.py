import json
from pathlib import Path

# Ruta independiente del directorio de trabajo
ARCHIVO_DATOS = (
    Path(__file__).resolve().parent
    / "data"
    / "datos_meteorologicos.json"
)


def cargar_datos():
    """Carga los registros existentes.

    Devuelve una lista vacía si el archivo no existe.
    Si el archivo es inválido, genera una excepción.
    """
    try:
        with ARCHIVO_DATOS.open("r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

    except FileNotFoundError:
        return []

    if not isinstance(datos, list):
        raise ValueError("El JSON debe contener una lista.")

    for registro in datos:
        if (
            not isinstance(registro, dict)
            or not isinstance(registro.get("fecha"), str)
            or not isinstance(registro.get("zona"), str)
        ):
            raise ValueError("El JSON contiene registros inválidos.")

    return datos


def guardar_datos(datos):
    """Guarda los registros mediante escritura atómica."""
    archivo_temporal = ARCHIVO_DATOS.with_suffix(".tmp")

    try:
        ARCHIVO_DATOS.parent.mkdir(
            parents=True, exist_ok=True
        )

        with archivo_temporal.open("w", encoding="utf-8") as archivo:
            json.dump(
                datos,
                archivo,
                ensure_ascii=False,
                indent=4,
                allow_nan=False
            )

        archivo_temporal.replace(ARCHIVO_DATOS)
        return True

    except (OSError, TypeError, ValueError) as error:
        print(f"Error al guardar los datos: {error}")
        return False

    finally:
        try:
            archivo_temporal.unlink(missing_ok=True)
        except OSError:
            pass


def existe_duplicado(datos, fecha, zona):
    """Comprueba si ya existe un registro con esa fecha y zona."""
    zona_normalizada = zona.strip().casefold()

    for registro in datos:
        if (
            registro.get("fecha") == fecha
            and registro.get("zona", "").strip().casefold()
            == zona_normalizada
        ):
            return True

    return False