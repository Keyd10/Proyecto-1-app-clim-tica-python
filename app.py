
from pathlib import Path
import logging

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)

import almacenamiento
import validaciones
import alertas
import estadisticas
import openmeteo


# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOG_FILE = DATA_DIR / "app.log"

DATA_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
    force=True
)

logger = logging.getLogger("EcoClimaWeb")

app = Flask(__name__)
app.secret_key = "ecoclima-clave-local"


# --------------------------------------------------
# FUNCIONES AUXILIARES
# --------------------------------------------------

def obtener_datos():
    """Carga los registros mediante almacenamiento.py."""
    return almacenamiento.cargar_datos()


def obtener_zonas():
    """Carga las zonas mediante validaciones.py."""
    return validaciones.cargar_zonas()


def validar_registro(registro):
    """Delega las validaciones en validaciones.py."""

    validaciones.validar_fecha(registro["fecha"])
    validaciones.validar_zona(registro["zona"])
    validaciones.validar_temperatura(registro["temperatura"])
    validaciones.validar_humedad(registro["humedad"])
    validaciones.validar_viento(registro["viento"])
    validaciones.validar_lluvia(registro["lluvia"])

    return registro


def convertir_mediciones(registro):
    """Convierte las mediciones a valores numéricos."""
    for campo in ("temperatura", "humedad", "viento", "lluvia"):
        registro[campo] = float(registro[campo])

    return registro


# --------------------------------------------------
# INICIO
# --------------------------------------------------

@app.route("/")
def inicio():

    try:
        datos = obtener_datos()

        alertas_activas = []

        for registro in datos:
            avisos = alertas.evaluar_alertas(registro)

            if avisos:
                alertas_activas.append({
                    "registro": registro,
                    "avisos": avisos
                })

        logger.info("Acceso al panel principal")

        return render_template(
            "index.html",
            total=len(datos),
            ultimos=list(reversed(datos[-10:])),
            alertas=alertas_activas,
            zonas=obtener_zonas()
        )

    except Exception:
        logger.exception("Error al cargar inicio")
        flash("Error al cargar los datos.", "error")
        return render_template(
            "index.html",
            total=0,
            ultimos=[],
            alertas=[],
            zonas=[]
        )


# --------------------------------------------------
# REGISTRAR MEDICIÓN
# --------------------------------------------------

@app.route("/registrar", methods=["POST"])
def registrar():

    try:

        registro = {
            "fecha": request.form.get("fecha", "").strip(),
            "zona": request.form.get("zona", "").strip(),
            "temperatura": request.form.get("temperatura", "").strip(),
            "humedad": request.form.get("humedad", "").strip(),
            "viento": request.form.get("viento", "").strip(),
            "lluvia": request.form.get("lluvia", "").strip()
        }

        validar_registro(registro)
        convertir_mediciones(registro)

        datos = obtener_datos()

        almacenamiento.agregar_registro(datos, registro)

        logger.info(
            "Registro añadido: fecha=%s zona=%s",
            registro["fecha"],
            registro["zona"]
        )

        flash("Medición registrada correctamente.", "success")

    except Exception as error:

        logger.exception("Error al registrar medición")
        flash(str(error), "error")

    return redirect(url_for("inicio"))


# --------------------------------------------------
# HISTÓRICO
# --------------------------------------------------

@app.route("/historico")
def historico():

    try:

        datos = obtener_datos()

        logger.info("Consulta del histórico")

        return render_template(
            "historico.html",
            datos=datos
        )

    except Exception:

        logger.exception("Error consultando histórico")
        flash("No se pudo consultar el histórico.", "error")

        return redirect(url_for("inicio"))


# --------------------------------------------------
# MODIFICAR REGISTRO
# --------------------------------------------------

@app.route("/modificar/<int:indice>", methods=["POST"])
def modificar(indice):

    try:

        datos = obtener_datos()

        if not 0 <= indice < len(datos):
            raise IndexError("Registro no encontrado.")

        campo = request.form.get("campo", "").strip()
        valor = request.form.get("valor", "").strip()

        validadores = {
            "fecha": validaciones.validar_fecha,
            "zona": validaciones.validar_zona,
            "temperatura": validaciones.validar_temperatura,
            "humedad": validaciones.validar_humedad,
            "viento": validaciones.validar_viento,
            "lluvia": validaciones.validar_lluvia
        }

        if campo not in validadores:
            raise ValueError("Campo no permitido.")

        validadores[campo](valor)

        if campo in ("temperatura", "humedad", "viento", "lluvia"):
            valor = float(valor)

        almacenamiento.modificar_registro(
            datos, indice, campo, valor
        )

        logger.info(
            "Registro modificado: índice=%s campo=%s",
            indice, campo
        )

        flash("Registro modificado correctamente.", "success")

    except Exception as error:

        logger.exception("Error modificando registro")
        flash(str(error), "error")

    return redirect(url_for("historico"))


# --------------------------------------------------
# BORRAR REGISTRO
# --------------------------------------------------

@app.route("/borrar/<int:indice>", methods=["POST"])
def borrar(indice):

    try:

        datos = obtener_datos()

        if not 0 <= indice < len(datos):
            raise IndexError("Registro no encontrado.")

        almacenamiento.borrar_registro(datos, indice)

        logger.info("Registro eliminado: índice=%s", indice)

        flash("Registro eliminado.", "success")

    except Exception as error:

        logger.exception("Error eliminando registro")
        flash(str(error), "error")

    return redirect(url_for("historico"))


# --------------------------------------------------
# CONSULTAR POR ZONA
# --------------------------------------------------

@app.route("/zona", methods=["GET", "POST"])
def consultar_zona():

    try:

        zonas = obtener_zonas()
        registros = []
        zona = ""

        if request.method == "POST":

            zona = request.form.get("zona", "").strip()

            validaciones.validar_zona(zona)

            datos = obtener_datos()

            registros = almacenamiento.filtrar_por_zona(
                datos, zona
            )

            logger.info(
                "Consulta por zona: %s. Resultados: %s",
                zona, len(registros)
            )

        return render_template(
            "zona.html",
            zonas=zonas,
            registros=registros,
            zona=zona
        )

    except Exception as error:

        logger.exception("Error consultando zona")
        flash(str(error), "error")

        return redirect(url_for("inicio"))


# --------------------------------------------------
# ESTADÍSTICAS
# --------------------------------------------------

@app.route("/estadisticas", methods=["GET", "POST"])
def ver_estadisticas():

    filas = []
    total = 0
    fecha_inicio = ""
    fecha_fin = ""

    try:

        if request.method == "POST":

            fecha_inicio = request.form.get(
                "fecha_inicio", ""
            ).strip()

            fecha_fin = request.form.get(
                "fecha_fin", ""
            ).strip()

            validaciones.validar_fecha(fecha_inicio)
            validaciones.validar_fecha(fecha_fin)

            if fecha_inicio > fecha_fin:
                raise ValueError(
                    "La fecha inicial no puede ser posterior a la final."
                )

            datos = obtener_datos()

            resultado = estadisticas.calcular_estadisticas(
                datos,
                fecha_inicio,
                fecha_fin
            )

            total = resultado.get("total_registros", 0)

            nombres = {
                "temperatura": ("Temperatura", "°C"),
                "humedad": ("Humedad", "%"),
                "viento": ("Viento", "km/h"),
                "lluvia": ("Lluvia", "mm")
            }

            for campo, (nombre, unidad) in nombres.items():

                valores = resultado.get(campo)

                if not valores:
                    continue

                moda = valores.get("moda")

                if isinstance(moda, (list, tuple)):
                    moda = ", ".join(map(str, moda))

                filas.append({
                    "variable": nombre,
                    "unidad": unidad,
                    "media": valores.get("media"),
                    "mediana": valores.get("mediana"),
                    "moda": moda,
                    "minimo": valores.get(
                        "minimo", valores.get("min")
                    ),
                    "maximo": valores.get(
                        "maximo", valores.get("max")
                    )
                })

            logger.info(
                "Estadísticas calculadas: %s - %s",
                fecha_inicio, fecha_fin
            )

        return render_template(
            "estadisticas.html",
            filas=filas,
            total=total,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin
        )

    except Exception as error:

        logger.exception("Error calculando estadísticas")
        flash(str(error), "error")

        return render_template(
            "estadisticas.html",
            filas=[],
            total=0,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin
        )


# --------------------------------------------------
# OPEN-METEO
# --------------------------------------------------

@app.route("/openmeteo", methods=["GET", "POST"])
def consultar_openmeteo():

    resultado = None
    ciudad = ""
    fecha_inicio = ""
    fecha_fin = ""

    try:

        if request.method == "POST":

            ciudad = request.form.get("ciudad", "").strip()
            fecha_inicio = request.form.get(
                "fecha_inicio", ""
            ).strip()
            fecha_fin = request.form.get(
                "fecha_fin", ""
            ).strip()

            validaciones.validar_ciudad(ciudad)
            validaciones.validar_fecha(fecha_inicio)
            validaciones.validar_fecha(fecha_fin)

            if fecha_inicio > fecha_fin:
                raise ValueError("Intervalo de fechas incorrecto.")

            resultado = openmeteo.obtener_datos_openmeteo(
                ciudad,
                fecha_inicio,
                fecha_fin
            )

            logger.info(
                "Consulta Open-Meteo: %s, %s - %s",
                ciudad, fecha_inicio, fecha_fin
            )

        return render_template(
            "openmeteo.html",
            resultado=resultado,
            ciudad=ciudad,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin
        )

    except Exception as error:

        logger.exception("Error en consulta Open-Meteo")
        flash(str(error), "error")

        return render_template(
            "openmeteo.html",
            resultado=None,
            ciudad=ciudad,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin
        )


# --------------------------------------------------
# ERRORES
# --------------------------------------------------

@app.errorhandler(404)
def pagina_no_encontrada(error):

    logger.warning("Página no encontrada: %s", request.path)

    return "Página no encontrada", 404


@app.errorhandler(500)
def error_servidor(error):

    logger.exception("Error interno del servidor")

    return "Error interno. Consulta data/app.log.", 500


# --------------------------------------------------
# EJECUCIÓN
# --------------------------------------------------

if __name__ == "__main__":

    logger.info("Inicio de EcoClima Web")

    app.run(debug=True)
