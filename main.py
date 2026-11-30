import validaciones
import almacenamiento

import json
from pathlib import Path
from openmeteo import (obtener_datos_openmeteo,mostrar_datos_openmeteo)

# Importamos las funciones de validación
import validaciones


# Archivo donde se guardan los registros meteorológicos
ARCHIVO_DATOS = Path("data") / "datos_meteorologicos.json"


def cargar_datos():
    """Carga los registros existentes. Si el archivo no existe, devuelve una lista vacía."""
    if not ARCHIVO_DATOS.exists():
        return []

    try:
        with ARCHIVO_DATOS.open("r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        if not isinstance(datos, list):
            print("Aviso: el archivo JSON no contiene una lista. Se iniciará vacío.")
            return []

        return datos

    except (json.JSONDecodeError, OSError) as error:
        print(f"No se pudieron leer los datos: {error}")
        return []


def guardar_datos(datos):
    """Guarda todos los registros en el archivo JSON."""
    try:
        ARCHIVO_DATOS.parent.mkdir(parents=True, exist_ok=True)

        with ARCHIVO_DATOS.open("w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, ensure_ascii=False, indent=4)

        return True

    except OSError as error:
        print(f"Error al guardar los datos: {error}")
        return False


def pedir_texto(mensaje, funcion_validadora):
    """Solicita un texto y comprueba que sea válido."""
    while True:
        valor = input(mensaje).strip()

        if funcion_validadora(valor):
            return valor

        print("El dato introducido no es válido. Inténtalo de nuevo.")


def pedir_fecha():
    """Solicita una fecha y comprueba que sea válida."""
    while True:
        fecha = input("Fecha (AAAA-MM-DD): ").strip()

        if validaciones.validar_fecha(fecha):
            return fecha

        print("Fecha no válida. Ejemplo correcto: 2026-11-24.")


def pedir_numero(mensaje, funcion_validadora):
    """Solicita un número y comprueba que sea válido."""
    while True:
        entrada = input(mensaje).strip().replace(",", ".")

        try:
            numero = float(entrada)

        except ValueError:
            print("Introduce un número válido.")
            continue

        if funcion_validadora(numero):
            return numero

        if funcion_validadora == validaciones.validar_temperatura:
            print("El valor de Temperaturano es válido. Inténtalo de nuevo entre {min} y {max}.".format(
            min=validaciones.min_temp,
            max=validaciones.max_temp
            ))
        elif funcion_validadora == validaciones.validar_humedad:
            print("El valor de Humedad no es válido. Inténtalo de nuevo entre {min} y {max}.".format(
            min=validaciones.min_humedad,
            max=validaciones.max_humedad
            ))
        elif funcion_validadora == validaciones.validar_viento:
            print("El valor de Velocidad del viento no es válido. Inténtalo de nuevo entre {min} y {max}.".format(
            min=validaciones.min_viento,
            max=validaciones.max_viento
            ))
        else:
            print("El valor de Lluvia no es válido. Inténtalo de nuevo entre {min} y {max}.".format(
                min=validaciones.min_lluvia,
                max=validaciones.max_lluvia
            ))


def registrar_dato(datos):
    """Pide los datos meteorológicos, los valida y los guarda."""
    print("\n--- Registrar datos meteorológicos ---")

    registro = {
        "fecha": pedir_fecha(),
        "zona": pedir_texto("Zona geográfica: ", validaciones.validar_zona),
        "temperatura": pedir_numero("Temperatura (°C): ", validaciones.validar_temperatura),
        "humedad": pedir_numero("Humedad (%): ", validaciones.validar_humedad),
        "viento": pedir_numero("Velocidad del viento (km/h): ", validaciones.validar_viento),
        "lluvia": pedir_numero("Lluvia (mm): ", validaciones.validar_lluvia),
    }

    try:
        if almacenamiento.agregar_registro(datos, registro):
            print("Registro guardado correctamente.")
    except almacenamiento.RegistroDuplicadoError as error:
        print(error)


def consultar_por_zona(datos):
    """Muestra los registros correspondientes a una zona."""
    print("\n--- Consultar datos por zona ---")

    zona_buscada = pedir_texto(
        "Introduce la zona que quieres consultar: ",
        validaciones.validar_zona
    )
    mostrar_registros(almacenamiento.filtrar_por_zona(datos, zona_buscada))


def consultar_historico(datos):
    """Muestra todos los registros guardados."""
    print("\n--- Histórico meteorológico ---")
    mostrar_registros(datos)


def mostrar_registros(registros):
    """Muestra una lista de registros de forma legible."""
    if not registros:
        print("No se han encontrado registros.")
        return

    for indice, registro in enumerate(registros, start=1):
        print(f"\nRegistro {indice}")
        print(f"  Fecha:        {registro.get('fecha', 'No disponible')}")
        print(f"  Zona:         {registro.get('zona', 'No disponible')}")
        print(f"  Temperatura:  {registro.get('temperatura', 'No disponible')} °C")
        print(f"  Humedad:      {registro.get('humedad', 'No disponible')} %")
        print(f"  Viento:       {registro.get('viento', 'No disponible')} km/h")
        print(f"  Lluvia:       {registro.get('lluvia', 'No disponible')} mm")


def seleccionar_registro(datos):
    """Permite seleccionar un registro mediante su número."""
    if not datos:
        print("No hay registros disponibles.")
        return None

    mostrar_registros(datos)

    while True:
        try:
            numero = int(input("\nNúmero del registro que quieres seleccionar: "))

            if 1 <= numero <= len(datos):
                return numero - 1

            print(f"Introduce un número entre 1 y {len(datos)}.")

        except ValueError:
            print("Debes introducir un número entero.")


def solicitar_modificacion(datos):
    """Permite modificar un campo de un registro y guardar los cambios."""
    print("\n--- Modificar registro ---")

    indice = seleccionar_registro(datos)

    if indice is None:
        return

    print("\n¿Qué dato quieres modificar?")
    print("1. Fecha")
    print("2. Zona")
    print("3. Temperatura")
    print("4. Humedad")
    print("5. Viento")
    print("6. Lluvia")

    opcion = input("Selecciona un campo (1-6): ").strip()

    if opcion == "1":
        nuevo_valor = pedir_fecha()
        campo = "fecha"

    elif opcion == "2":
        nuevo_valor = pedir_texto("Nueva zona geográfica: ", validaciones.validar_zona)
        campo = "zona"

    elif opcion == "3":
        nuevo_valor = pedir_numero("Nueva temperatura (°C): ", validaciones.validar_temperatura)
        campo = "temperatura"

    elif opcion == "4":
        nuevo_valor = pedir_numero("Nueva humedad (%): ", validaciones.validar_humedad)
        campo = "humedad"

    elif opcion == "5":
        nuevo_valor = pedir_numero("Nueva velocidad del viento (km/h): ", validaciones.validar_viento)
        campo = "viento"

    elif opcion == "6":
        nuevo_valor = pedir_numero("Nueva lluvia (mm): ", validaciones.validar_lluvia)
        campo = "lluvia"

    else:
        print("Opción no válida.")
        return

    if almacenamiento.modificar_registro(datos, indice, campo, nuevo_valor):
        print("Registro modificado correctamente.")
    else:
        print("No se pudieron guardar los cambios. Se conserva el registro anterior.")


def solicitar_borrado(datos):
    """Pide confirmación antes de borrar el registro seleccionado."""
    print("\n--- Borrar registro ---")

    indice = seleccionar_registro(datos)

    if indice is None:
        return

    registro = datos[indice]

    print("\nRegistro seleccionado:")
    mostrar_registros([registro])

    confirmacion = input(
        "\n¿Estás seguro de que quieres borrar este registro? (s/n): "
    ).strip().lower()

    if confirmacion != "s":
        print("Operación cancelada.")
        return

    if almacenamiento.borrar_registro(datos, indice):
        print("Registro eliminado correctamente.")
    else:
        print("No se pudo guardar el borrado. Se conserva el registro.")
        datos.insert(indice, registro_eliminado)
        print("No se pudo guardar el borrado. Se ha recuperado el registro.")

def consultar_openmeteo():
    print("\n--- Consulta histórica Open-Meteo ---")

    ciudad = pedir_texto(
        "Zona geográfica: ",
        validaciones.validar_zona
    )

    fecha_inicio = pedir_fecha()
    fecha_fin = pedir_fecha()

    datos = obtener_datos_openmeteo(
        ciudad,
        fecha_inicio,
        fecha_fin
    )

    mostrar_datos_openmeteo(datos, ciudad)

def mostrar_menu():
    """Presenta las opciones disponibles."""
    print("\n========== APLICACIÓN CLIMÁTICA ==========")
    print("1. Registrar datos meteorológicos")
    print("2. Consultar datos por zona")
    print("3. Consultar histórico local")
    print("4. Consultar histórico Open-Meteo")
    print("5. Modificar un registro")
    print("6. Borrar un registro")
    print("7. Salir")
    print("==========================================")



def main():
    """Función principal: controla el menú de la aplicación."""
    try:
        datos = almacenamiento.cargar_datos()
    except (OSError, ValueError) as error:
        print(f"No se pudieron cargar los datos: {error}")
        return

    while True:
        mostrar_menu()
        opcion = input("Selecciona una opción (1-6): ").strip()

        if opcion == "1":
            registrar_dato(datos)

        elif opcion == "2":
            consultar_por_zona(datos)

        elif opcion == "3":
            consultar_historico(datos)

        elif opcion == "4":
            solicitar_modificacion(datos)

        elif opcion == "5":
            solicitar_borrado(datos)
            consultar_openmeteo()

        elif opcion == "5":
            modificar_registro(datos)

        elif opcion == "6":
            borrar_registro(datos)

        elif opcion == "7":
            print("Aplicación finalizada. ¡Hasta pronto!")
            break

        else:
            print("Opción no válida. Selecciona una opción del 1 al 6.")



if __name__ == "__main__":
    main()
