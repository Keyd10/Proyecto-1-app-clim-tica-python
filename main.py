"""Interfaz de consola para la aplicación meteorológica."""
import logging
import time
from pathlib import Path

import almacenamiento
import validaciones
from alertas import evaluar_alertas

from openmeteo import (
    obtener_coordenadas,
    obtener_datos_openmeteo,
    mostrar_datos_openmeteo
)

logger = logging.getLogger(__name__)
ARCHIVO_LOG = Path(__file__).resolve().parent / "data" / "app.log"


def configurar_logs():
    """Configura el registro al ejecutar la aplicación."""
    configuracion = {
        "level": logging.INFO,
        "format": "%(asctime)s - %(levelname)s - %(message)s",
    }
    try:
        ARCHIVO_LOG.parent.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(filename=ARCHIVO_LOG, encoding="utf-8", **configuracion)
    except OSError as error:
        logging.basicConfig(**configuracion)
        logger.warning("No se pudo abrir el archivo de logs: %s", error)


# Segundos que dura la carga simulada del histórico (0 para desactivarla)
SEGUNDOS_CARGA = 1

# campo -> (etiqueta del prompt, función validadora o None si es especial)
CAMPOS_NUMERICOS = {
    "temperatura": ("Temperatura (°C)", validaciones.validar_temperatura),
    "humedad": ("Humedad (%)", validaciones.validar_humedad),
    "viento": ("Velocidad del viento (km/h)", validaciones.validar_viento),
    "lluvia": ("Lluvia (mm)", validaciones.validar_lluvia),
}

ERROR_CIUDAD = (
    "\nZona no válida. Revisa las reglas:\n"
    "  • Usa letras o números romanos (ej. Madrid, MADRID, Getafe Sector III).\n"
    "  • Sin dígitos (0-9) ni 3 o más letras iguales seguidas.\n"
    "  • Sin mezclar mayúsculas y minúsculas en una palabra (ej. mADRID).\n"
)

# Orden del menú de modificación
CAMPOS_MENU = ["fecha", "zona", *CAMPOS_NUMERICOS]


def pedir_texto(
    mensaje,
    funcion_validadora,
    mensaje_error="El dato introducido no es válido. Inténtalo de nuevo.",
):
    """Solicita un texto y comprueba que sea válido."""
    while True:
        valor = input(mensaje).strip()

        if funcion_validadora(valor):
            return valor

        print(mensaje_error)
        logger.warning("Entrada de texto no válida.")


def pedir_fecha(mensaje="Fecha (AAAA-MM-DD): "):
    while True:
        fecha = input(mensaje).strip()

        if validaciones.validar_fecha(fecha):
            return fecha

        print("Fecha no válida. Tiene que estar entre 2021-01-01 y hoy con formato YYYY-MM-DD.")
        logger.warning("Fecha no válida.")

def pedir_numero(mensaje, funcion_validadora, campo):
    while True:
        entrada = input(mensaje).strip().replace(",", ".")

        try:
            numero = float(entrada)
        except ValueError:
            print("Introduce un número válido.")
            logger.warning("Entrada no numérica para %s.", campo)
            continue

        if funcion_validadora(numero):
            return numero

        minimo, maximo = validaciones.RANGOS[campo]
        print(
            f"Valor no válido. Debe estar entre {minimo} y {maximo}."
        )


def mostrar_zonas():
    """Muestra las zonas geográficas disponibles."""
    print("\n--- ZONAS DE MADRID ---")
    for numero, zona in enumerate(validaciones.ZONAS, start=1):
        print(f"{numero}. {zona}")


def pedir_zona(prefijo=""):
    """Solicita una zona del catálogo por número o nombre."""
    zonas = validaciones.ZONAS
    por_numero = {str(numero): zona for numero, zona in enumerate(zonas, 1)}
    por_nombre = {zona.casefold(): zona for zona in zonas}

    while True:
        mostrar_zonas()
        opcion = input(
            f"{prefijo}Selecciona una zona (1-{len(zonas)}) o escribe su nombre: "
        ).strip()
        zona = por_numero.get(opcion) or por_nombre.get(opcion.casefold())
        if zona is not None:
            return zona

        print("Zona no válida. Indica un número o nombre de la lista.")
        logger.warning("Selección de zona no válida.")


def pedir_campo(campo):
    """Solicita el valor de un campo concreto, validado."""
    if campo == "fecha":
        return pedir_fecha()
    if campo == "zona":
        return pedir_zona("Nueva ")
    etiqueta, validador = CAMPOS_NUMERICOS[campo]
    return pedir_numero(f"Nuevo valor de {etiqueta}: ", validador, campo)


def registrar_dato(datos):
    """Pide los datos meteorológicos, los valida y los guarda."""

    while True:
        print("\n--- Registrar datos meteorológicos ---")

        fecha = pedir_fecha()
        zona = pedir_zona()

        if almacenamiento.existe_duplicado(datos, fecha, zona):
            print(f"Ya existe un registro para {fecha} en la zona {zona}.")
            logger.warning("Alta duplicada para %s en %s.", fecha, zona)
        else:
            registro: dict[str, str | float] = {
                "fecha": fecha,
                "zona": zona
            }

            for campo, (etiqueta, validador) in CAMPOS_NUMERICOS.items():
                registro[campo] = pedir_numero(
                    f"{etiqueta}: ",
                    validador,
                    campo,
                )

            try:
                if almacenamiento.agregar_registro(datos, registro):
                    print("Registro guardado correctamente.")
                    logger.info("Alta guardada para %s en %s.", fecha, zona)
                    mostrar_alertas(registro)
                else:
                    print("No se pudo guardar el registro.")
                    logger.error("No se pudo guardar el alta para %s en %s.", fecha, zona)
            except almacenamiento.RegistroDuplicadoError as error:
                logger.warning("Operación rechazada por duplicado: %s", error)
                print(error)

        otra = input(
            "\n¿Deseas registrar otra medición? (s/n): "
        ).strip().lower()

        if otra != "s":
            break


def consultar_por_zona(datos):
    """Muestra los registros correspondientes a una zona."""
    print("\n--- Consultar datos por zona ---")

    zona_buscada = pedir_zona()
    resultados = almacenamiento.filtrar_por_zona(datos, zona_buscada)
    mostrar_registros(resultados)
    logger.info("Consulta local de %s: %d registros.", zona_buscada, len(resultados))


def simular_carga(mensaje="Cargando datos", segundos=SEGUNDOS_CARGA):
    """Muestra una cuenta atrás para simular el tiempo de carga."""
    for restante in range(segundos, 0, -1):
        print(f"{mensaje}... {restante}", end="\r", flush=True)
        time.sleep(1)
    # Borra la línea del contador antes de mostrar los datos
    print(" " * (len(mensaje) + 10), end="\r", flush=True)


def consultar_historico(datos):
    """Muestra todos los registros guardados."""
    print("\n--- Histórico meteorológico ---")
    simular_carga()
    logger.info("Consulta del histórico local: %d registros.", len(datos))
    mostrar_registros(datos)

def consultar_openmeteo():
    """Consulta datos históricos de Open-Meteo."""

    print("\n--- DATOS EXTERNOS OPEN-METEO ---")

    ciudad = pedir_texto(
        "Introduce la ciudad que quieres consultar: ",
        validaciones.validar_ciudad,
        ERROR_CIUDAD,
    )

    coordenadas = obtener_coordenadas(ciudad)

    if coordenadas is None:
        logger.warning("Open-Meteo no encontró coordenadas para %s.", ciudad)
        return

    print("\n--- Seleccione el rango de fechas que desea consultar ---")
    fecha_inicio = pedir_fecha("Fecha inicio (AAAA-MM-DD): ")
    while True:
        fecha_fin = pedir_fecha("Fecha fin (AAAA-MM-DD): ")

        if fecha_fin >= fecha_inicio:
            break
        print("La fecha final debe ser posterior o igual a la fecha inicial.")
        logger.warning("Rango de fechas invertido para Open-Meteo.")

    datos = obtener_datos_openmeteo(
        ciudad,
        fecha_inicio,
        fecha_fin
    )

    if datos is None:
        logger.warning("La consulta a Open-Meteo no se completó para %s.", ciudad)
        return

    if "daily" not in datos:
        print("No se encontraron datos meteorológicos para esa consulta.")
        logger.warning("Open-Meteo no devolvió datos diarios para %s.", ciudad)
        return

    mostrar_datos_openmeteo(datos, ciudad)
    logger.info("Consulta a Open-Meteo para %s del %s al %s.", ciudad, fecha_inicio, fecha_fin)

def mostrar_alertas(registro):
    """Muestra una línea por cada alerta activa."""
    for aviso in evaluar_alertas(registro):
        logger.warning("Alerta meteorológica: %s", aviso)
        print(f"  [ALERTA] {aviso}")


def mostrar_registros(registros, inicio=1):
    """Muestra una lista de registros de forma legible."""
    if not registros:
        print("No se han encontrado registros.")
        return


    for indice, registro in enumerate(registros, start=inicio):
        print(f"\nRegistro {indice}")
        print(f"  Fecha:        {registro.get('fecha', 'No disponible')}")
        print(f"  Zona:         {registro.get('zona', 'No disponible')}")
        print(f"  Temperatura:  {registro.get('temperatura', 'No disponible')} °C")
        print(f"  Humedad:      {registro.get('humedad', 'No disponible')} %")
        print(f"  Viento:       {registro.get('viento', 'No disponible')} km/h")
        print(f"  Lluvia:       {registro.get('lluvia', 'No disponible')} mm")
        mostrar_alertas(registro)


def seleccionar_registro(datos):
    """Permite seleccionar un registro mediante su número."""
    if not datos:
        print("No hay registros disponibles.")
        return None

    mostrar_registros(datos)

    while True:
        try:
            numero = int(input("\nNúmero del registro que quieres seleccionar: "))
        except ValueError:
            print("Debes introducir un número entero.")
            continue

        if 1 <= numero <= len(datos):
            return numero - 1

        print(f"Introduce un número entre 1 y {len(datos)}.")


def modificar_registro(datos):
    """Permite modificar un campo de un registro y guardar los cambios."""
    print("\n--- Modificar registro ---")

    indice = seleccionar_registro(datos)
    if indice is None:
        return

    print("\n¿Qué dato quieres modificar?")
    for numero, campo in enumerate(CAMPOS_MENU, start=1):
        print(f"{numero}. {campo.capitalize()}")

    opcion = input(f"Selecciona un campo (1-{len(CAMPOS_MENU)}): ").strip()

    try:
        numero = int(opcion)
    except ValueError:
        print("Opción no válida.")
        return

    if not opcion.isdecimal() or not 1 <= numero <= len(CAMPOS_MENU):
        print("Opción no válida.")
        return

    campo = CAMPOS_MENU[numero - 1]
    nuevo_valor = pedir_campo(campo)

    try:
        if almacenamiento.modificar_registro(datos, indice, campo, nuevo_valor):
            print("Registro modificado correctamente.")
            logger.info("Modificado el campo %s del registro %d.", campo, indice + 1)
        else:
            print("No se pudieron guardar los cambios.")
            logger.error("No se pudo modificar el registro %d.", indice + 1)
    except almacenamiento.RegistroDuplicadoError as error:
        logger.warning("Operación rechazada por duplicado: %s", error)
        print(error)


def borrar_registro(datos):
    """Permite borrar un registro del archivo JSON."""
    print("\n--- Borrar registro ---")

    indice = seleccionar_registro(datos)
    if indice is None:
        return

    print("\nRegistro seleccionado:")
    mostrar_registros([datos[indice]], inicio=indice + 1)

    confirmacion = input(
        "\n¿Estás seguro de que quieres borrar este registro? (s/n): "
    ).strip().lower()

    if confirmacion != "s":
        print("Operación cancelada.")
        logger.info("Borrado cancelado para el registro %d.", indice + 1)
        return

    if almacenamiento.borrar_registro(datos, indice):
        print("Registro eliminado correctamente.")
        logger.info("Eliminado el registro %d.", indice + 1)
    else:
        print("No se pudo guardar el borrado.")
        logger.error("No se pudo borrar el registro %d.", indice + 1)


def mostrar_menu():
    """Presenta las opciones disponibles."""
    print("\n========== APLICACIÓN CLIMÁTICA ==========")
    print("1. Registrar datos meteorológicos")
    print("2. Consultar datos por zona")
    print("3. Consultar histórico local")
    print("4. Consultar datos externos Open-Meteo")
    print("5. Modificar un registro")
    print("6. Borrar un registro")
    print("7. Salir")
    print("==========================================")


def main():
    """Función principal: controla el menú de la aplicación."""
    logger.info("Aplicación iniciada.")
    try:
        datos = almacenamiento.cargar_datos()
    except (OSError, ValueError) as error:
        print(f"No se pudieron cargar los datos: {error}")
        logger.error("No se pudieron cargar los datos: %s", error)
        return

    acciones = {
        "1": registrar_dato,
        "2": consultar_por_zona,
        "3": consultar_historico,
        "4": lambda datos: consultar_openmeteo(),
        "5": modificar_registro,
        "6": borrar_registro,

    }
    try:
        while True:
            mostrar_menu()
            opcion = input("Selecciona una opción (1-7): ").strip()

            if opcion in acciones:
                logger.info("Opción de menú seleccionada: %s.", opcion)
                acciones[opcion](datos)
            elif opcion == "7":
                print("Aplicación finalizada. ¡Hasta pronto!")
                logger.info("Aplicación cerrada normalmente.")
                break
            else:
                print("Opción no válida. Selecciona una opción del 1 al 7.")
                logger.warning("Opción de menú no válida.")
    except (EOFError, KeyboardInterrupt):
        print("\nAplicación interrumpida. ¡Hasta pronto!")
        logger.info("Aplicación interrumpida.")

if __name__ == "__main__":
    configurar_logs()
    main()
