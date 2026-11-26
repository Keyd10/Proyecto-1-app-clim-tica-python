import json
from datetime import datetime
from pathlib import Path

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


def pedir_texto(mensaje):
    """Solicita un texto obligatorio."""
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("El campo no puede estar vacío.")


def pedir_fecha():
    """Solicita una fecha con formato AAAA-MM-DD."""
    while True:
        fecha = input("Fecha (AAAA-MM-DD): ").strip()
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
            return fecha
        except ValueError:
            print("Fecha no válida. Ejemplo correcto: 2026-11-24.")


def pedir_temperatura(mensaje, minimo=-60, maximo=60):
    """Solicita un número y comprueba sus límites cuando corresponda."""
    while True:
        entrada = input(mensaje).strip().replace(",", ".")
        try:
            numero = float(entrada)
            if minimo is not None and numero < minimo:
                print(f"El valor debe ser como mínimo {minimo}.")
                continue
            if maximo is not None and numero > maximo:
                print(f"El valor debe ser como máximo {maximo}.")
                continue
            return numero
        except ValueError:
            print("Introduce un número válido.")

def pedir_humedad(mensaje, minimo=0, maximo=100):
    """Solicita un número y comprueba sus límites cuando corresponda."""
    while True:
        entrada = input(mensaje).strip().replace(",", ".")
        try:
            numero = float(entrada)
            if minimo is not None and numero < minimo:
                print(f"El valor debe ser como mínimo {minimo}.")
                continue
            if maximo is not None and numero > maximo:
                print(f"El valor debe ser como máximo {maximo}.")
                continue
            return numero
        except ValueError:
            print("Introduce un número válido.")

def pedir_viento(mensaje, minimo=0, maximo=300):
    """Solicita un número y comprueba sus límites cuando corresponda."""
    while True:
        entrada = input(mensaje).strip().replace(",", ".")
        try:
            numero = float(entrada)
            if minimo is not None and numero < minimo:
                print(f"El valor debe ser como mínimo {minimo}.")
                continue
            if maximo is not None and numero > maximo:
                print(f"El valor debe ser como máximo {maximo}.")
                continue
            return numero
        except ValueError:
            print("Introduce un número válido.")

def pedir_lluvia(mensaje, minimo=0, maximo=1000):
    """Solicita un número y comprueba sus límites cuando corresponda."""
    while True:
        entrada = input(mensaje).strip().replace(",", ".")
        try:
            numero = float(entrada)
            if minimo is not None and numero < minimo:
                print(f"El valor debe ser como mínimo {minimo}.")
                continue
            if maximo is not None and numero > maximo:
                print(f"El valor debe ser como máximo {maximo}.")
                continue
            return numero
        except ValueError:
            print("Introduce un número válido.")


def registrar_dato(datos):
    """Pide los datos meteorológicos, los valida y los guarda."""
    print("\n--- Registrar datos meteorológicos ---")

    registro = {
        "fecha": pedir_fecha(),
        "zona": pedir_texto("Zona geográfica: "),
        "temperatura": pedir_temperatura("Temperatura (°C): "),
        "humedad": pedir_humedad("Humedad (%): ", 0, 100),
        "viento": pedir_viento("Velocidad del viento (km/h): ", 0),
        "lluvia": pedir_lluvia("Lluvia (mm): ", 0),
    }

    datos.append(registro)

    if guardar_datos(datos):
        print("Registro guardado correctamente.")
    else:
        # Evita dejar en memoria un registro que no se ha podido guardar.
        datos.pop()


def consultar_por_zona(datos):
    """Muestra los registros correspondientes a una zona."""
    print("\n--- Consultar datos por zona ---")
    zona_buscada = pedir_texto("Introduce la zona que quieres consultar: ").casefold()

    resultados = [
        registro for registro in datos
        if registro.get("zona", "").casefold() == zona_buscada
    ]

    mostrar_registros(resultados)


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


def mostrar_menu():
    """Presenta las opciones disponibles."""
    print("\n========== APLICACIÓN CLIMÁTICA ==========")
    print("1. Registrar datos meteorológicos")
    print("2. Consultar datos por zona")
    print("3. Consultar histórico")
    print("4. Salir")
    print("==========================================")


def main():
    """Función principal: controla el menú de la aplicación."""
    datos = cargar_datos()

    while True:
        mostrar_menu()
        opcion = input("Selecciona una opción (1-4): ").strip()

        if opcion == "1":
            registrar_dato(datos)
        elif opcion == "2":
            consultar_por_zona(datos)
        elif opcion == "3":
            consultar_historico(datos)
        elif opcion == "4":
            print("Aplicación finalizada. ¡Hasta pronto!")
            break
        else:
            print("Opción no válida. Selecciona 1, 2, 3 o 4.")


if __name__ == "__main__":
    main()
