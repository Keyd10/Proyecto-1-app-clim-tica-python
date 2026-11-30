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
RANGOS_METEOROLOGICOS = {
    "temperatura": (-20.0, 50.0, "°C"),
    "humedad": (0.0, 100.0, "%"),
    "viento": (0.0, 150.0, "km/h"),
    "lluvia": (0.0, None, "mm"),
}


def formatear_error_validacion(campo: str, valor=None, motivo: str = "rango") -> str:
    """Devuelve un mensaje explicando el error y el rango o formato válido."""
    campo_limpio = campo.strip().lower()

    if campo_limpio in RANGOS_METEOROLOGICOS:
        minimo, maximo, unidad = RANGOS_METEOROLOGICOS[campo_limpio]
        rango_texto = (
            f"entre {minimo} y {maximo} {unidad}"
            if maximo is not None
            else f"mayor o igual que {minimo} {unidad}"
        )
        if motivo == "tipo":
            return f"'{campo_limpio}' debe ser un número (rango válido: {rango_texto})."
        actual = f" ({valor} {unidad})" if valor is not None else ""
        return f"'{campo_limpio}'{actual} fuera de rango. Debe estar {rango_texto}."

    if campo_limpio == "fecha":
        return "La 'fecha' debe tener formato AAAA-MM-DD (ej. 2026-11-27)."

    if campo_limpio == "zona":
        return "La 'zona' no puede estar vacía."

    return f"Valor no válido en '{campo}'. Revísalo e inténtalo de nuevo."


def mostrar_error_y_preparar_reintento(mensaje: str) -> str:
    """Muestra el error en pantalla e indica que se puede reintentar."""
    print(f"\n[ERROR] {mensaje}")
    print("Vuelve a introducir el dato para continuar.\n")
    return mensaje
