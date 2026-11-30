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


class RegistroDuplicadoError(ValueError):
    """Ya existe una medición para la fecha y la zona indicadas."""


def agregar_registro(datos, registro):
    """Guarda una nueva medición y actualiza la lista si se guardó."""
    fecha = registro["fecha"]
    zona = registro["zona"]
    if existe_duplicado(datos, fecha, zona):
        raise RegistroDuplicadoError(
            f"Ya existe un registro para {fecha} en la zona {zona}."
        )

    if guardar_datos([*datos, registro]):
        datos.append(registro)
        return True
    return False


def modificar_registro(datos, indice, campo, nuevo_valor):
    """Guarda el campo editado y actualiza la lista si se guardó."""
    registro = datos[indice].copy()
    registro[campo] = nuevo_valor
    datos_actualizados = datos.copy()
    datos_actualizados[indice] = registro

    if guardar_datos(datos_actualizados):
        datos[indice] = registro
        return True
    return False


def borrar_registro(datos, indice):
    """Guarda el borrado y actualiza la lista si se guardó."""
    datos_actualizados = datos.copy()
    datos_actualizados.pop(indice)

    if guardar_datos(datos_actualizados):
        datos.pop(indice)
        return True
    return False


def filtrar_por_zona(datos, zona):
    """Devuelve las mediciones de la zona sin distinguir mayúsculas."""
    zona_buscada = zona.casefold()
    return [
        registro for registro in datos
        if registro.get("zona", "").casefold() == zona_buscada
    ]
