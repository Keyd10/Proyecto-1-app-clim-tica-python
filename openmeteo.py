import requests

def obtener_coordenadas(ciudad):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={ciudad}"

    respuesta = requests.get(url)
    datos = respuesta.j
    i
    if "results" not in datos:
        print("\n⚠️  No se encontraron datos para esa zona.\n"
    "Prueba con el nombre de una ciudad, municipio, provincia o país.\n"
    "Ejemplos: Getafe, Madrid, Toledo, España.\n")
        return None

    return (
        datos["results"][0]["latitude"],
        datos["results"][0]["longitude"]
    )

def mostrar_datos_openmeteo(datos, ciudad):
    daily = datos["daily"]

    print(f"\n=== HISTÓRICO METEOROLÓGICO DE {ciudad.upper()} ===\n")

    print(
        f"{'Fecha':<12}"
        f"{'Temp (°C)':<12}"
        f"{'Humedad (%)':<14}"
        f"{'Viento':<12}"
        f"{'Lluvia':<12}"
    )

    print("-" * 62)

    for i in range(len(daily["time"])):
        print(
            f"{daily['time'][i]:<12}"
            f"{daily['temperature_2m_mean'][i]:<12}"
            f"{daily['relative_humidity_2m_mean'][i]:<14}"
            f"{daily['wind_speed_10m_max'][i]:<12}"
            f"{daily['precipitation_sum'][i]:<12}"
        )

def obtener_datos_openmeteo(ciudad, fecha_inicio, fecha_fin):

    coordenadas = obtener_coordenadas(ciudad)

    if coordenadas is None:
        return None

    latitud, longitud = coordenadas

    url = (
        f"https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={latitud}"
        f"&longitude={longitud}"
        f"&start_date={fecha_inicio}"
        f"&end_date={fecha_fin}"
        f"&daily=temperature_2m_mean,"
        f"precipitation_sum,"
        f"wind_speed_10m_max,"
        f"relative_humidity_2m_mean"
        f"&timezone=Europe/Berlin"
    )

    respuesta = requests.get(url)
    datos = respuesta.json()

    return datossts.get(url)
    datos = respuesta.json()

    return datos