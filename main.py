from datetime import datetime
from almacenamiento import cargar_datos, guardar_datos, existe_duplicado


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


def pedir_numero(mensaje, minimo=None, maximo=None):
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

    fecha = pedir_fecha()
    zona = pedir_texto("Zona geográfica: ")

    if existe_duplicado(datos, fecha, zona):
        print("Error: ya existe un registro para esa fecha y zona.")
        return

    registro = {
        "fecha": fecha,
        "zona": zona,
        "temperatura": pedir_numero("Temperatura (°C): "),
        "humedad": pedir_numero("Humedad (%): ", 0, 100),
        "viento": pedir_numero("Velocidad del viento (km/h): ", 0),
        "lluvia": pedir_numero("Lluvia (mm): ", 0),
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
    try:
        datos = cargar_datos()
    except (OSError, ValueError) as error:
        print(f"Error al cargar los datos: {error}")
        print("Aplicación detenida para proteger el histórico.")
        return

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
