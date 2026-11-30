import json
from pathlib import Path
from tempfile import NamedTemporaryFile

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
    archivo_temporal = None

    try:
        ARCHIVO_DATOS.parent.mkdir(parents=True, exist_ok=True)

        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=ARCHIVO_DATOS.parent,
            prefix=f".{ARCHIVO_DATOS.name}.",
            suffix=".tmp",
            delete=False,
        ) as archivo:
            archivo_temporal = Path(archivo.name)
            json.dump(
                datos,
                archivo,
                ensure_ascii=False,
                indent=4,
                allow_nan=False,
            )

        archivo_temporal.replace(ARCHIVO_DATOS)
        return True

    except (OSError, TypeError, ValueError) as error:
        print(f"Error al guardar los datos: {error}")
        return False

    finally:
        try:
            if archivo_temporal is not None:
                archivo_temporal.unlink(missing_ok=True)
        except OSError:
            pass


def _normalizar_zona(zona):
    return zona.strip().casefold()


def _clave_registro(fecha, zona):
    return fecha.strip(), _normalizar_zona(zona)


def existe_duplicado(datos, fecha, zona):
    """Comprueba si ya existe un registro con esa fecha y zona."""
    clave = _clave_registro(fecha, zona)
    return any(
        _clave_registro(registro.get("fecha", ""), registro.get("zona", "")) == clave
        for registro in datos
    )


class RegistroDuplicadoError(ValueError):
    """Ya existe una medición para la fecha y la zona indicadas."""


def _comprobar_duplicado(datos, registro):
    fecha = registro["fecha"]
    zona = registro["zona"]
    if existe_duplicado(datos, fecha, zona):
        raise RegistroDuplicadoError(
            f"Ya existe un registro para {fecha} en la zona {zona}."
        )


def agregar_registro(datos, registro):
    """Guarda una nueva medición y actualiza la lista si se guardó."""
    _comprobar_duplicado(datos, registro)

    if guardar_datos([*datos, registro]):
        datos.append(registro)
        return True
    return False


def modificar_registro(datos, indice, campo, nuevo_valor):
    """Guarda el campo editado y actualiza la lista si se guardó."""
    anterior = datos[indice]
    registro = anterior.copy()
    registro[campo] = nuevo_valor
    if campo in ("fecha", "zona") and _clave_registro(
        registro["fecha"], registro["zona"]
    ) != _clave_registro(anterior["fecha"], anterior["zona"]):
        otros_registros = datos.copy()
        otros_registros.pop(indice)
        _comprobar_duplicado(otros_registros, registro)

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
    """Devuelve las mediciones de la zona ignorando mayúsculas y espacios extremos."""
    zona_buscada = _normalizar_zona(zona)
    return [
        registro for registro in datos
        if _normalizar_zona(registro.get("zona", "")) == zona_buscada
    ]
