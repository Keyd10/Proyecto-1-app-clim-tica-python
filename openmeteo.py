import requests


def obtener_datos_openmeteo():
    url = "https://api.open-meteo.com/v1/forecast?latitude=40.42&longitude=-3.70&current=temperature_2m,relative_humidity_2m,rain,wind_speed_10m"

    respuesta = requests.get(url)

    datos = respuesta.json()

    registro = {
        "fecha": datos["current"]["time"],
        "zona": "Madrid",
        "temperatura": datos["current"]["temperature_2m"],
        "humedad": datos["current"]["relative_humidity_2m"],
        "viento": datos["current"]["wind_speed_10m"],
        "lluvia": datos["current"]["rain"]
    }

    print(registro)


obtener_datos_openmeteo()
