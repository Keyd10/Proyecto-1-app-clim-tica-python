# Aplicación climática en Python

## Objetivo

Esta aplicación de terminal permite a los técnicos municipales digitalizar las mediciones que recogen en estaciones meteorológicas manuales. Para cada fecha y zona, el técnico registra la temperatura, la humedad, la velocidad del viento y la cantidad de lluvia. La aplicación valida los datos introducidos y guarda las mediciones en un archivo JSON para poder consultar el histórico por zona.
## Contexto y problema

El Ayuntamiento cuenta con estaciones automáticas, pero parte de la red urbana depende aún de mediciones manuales enviadas en partes de papel al final de la jornada. Esto provoca retrasos y errores de formato que dificultan:

- Centralizar las mediciones de distintos distritos.
- Detectar errores humanos o valores imposibles antes de guardar (por ejemplo, temperaturas extremas incoherentes o humedades fuera de rango).
- Identificar situaciones de riesgo (calor, viento o lluvia) para activar protocolos.
- Mantener un histórico fiable para consultar por zona y comparar anomalías.
## Funcionalidades disponibles

Al ejecutar la aplicación, el menú ofrece seis opciones:

| Opción | Qué permite hacer |
|---|---|
| 1. Registrar datos meteorológicos | Introducir la fecha, la zona, la temperatura (°C), la humedad (%), el viento (km/h) y la lluvia (mm). La medición se guarda en el archivo JSON. |
| 2. Consultar datos por zona | Escribir el nombre de una zona para ver sus mediciones. La búsqueda admite mayúsculas y minúsculas. |
| 3. Consultar histórico | Ver todas las mediciones guardadas, con su fecha, zona y valores meteorológicos. |
| 4. Modificar un registro | Seleccionar una medición y elegir el campo que se quiere actualizar. |
| 5. Borrar un registro | Seleccionar una medición y confirmar su eliminación. |
| 6. Salir | Cerrar la aplicación. |

## Estructura del proyecto

| Archivo o carpeta | Función |
|---|---|
| `main.py` | Inicia la aplicación y muestra el menú para registrar, consultar, modificar y borrar mediciones. |
| `validaciones.py` | Comprueba la fecha, la zona y los valores de temperatura, humedad, viento y lluvia. |
| `almacenamiento.py` | Contiene funciones para cargar y guardar registros en JSON y detectar duplicados por fecha y zona. |
| `alertas.py` | Comprueba si una medición supera el umbral indicado para calor, viento o lluvia. |
| `openmeteo.py` | Script independiente que consulta los datos meteorológicos actuales de Madrid en Open-Meteo y muestra el resultado en la terminal. |
| `data/` | Carpeta donde se guarda el histórico local en `datos_meteorologicos.json`. |
| `requirements.txt` | Lista las dependencias declaradas para instalar con `pip`. |
| `.gitignore` | Indica a Git qué archivos y carpetas locales debe ignorar, como `.venv/`. |

## Requisitos

- **Python 3.** El proyecto se ha probado con Python 3.12. La aplicación de terminal (`main.py`) utiliza la biblioteca estándar de Python.
- **Git** para clonar el repositorio.
- **pip** para instalar las dependencias. El archivo `requirements.txt` incluye `pytest` para ejecutar las pruebas.
- **Para usar `openmeteo.py`** se necesita conexión a Internet y tener instalada la biblioteca `requests`. Actualmente se instala por separado.

## Instalación y puesta en marcha

### 1. Clonar el proyecto

Abre PowerShell y ejecuta:

```powershell
git clone https://github.com/Keyd10/Proyecto-1-app-clim-tica-python.git
cd Proyecto-1-app-clim-tica-python
```

### 2. Crear y activar el entorno virtual

Desde la carpeta del proyecto, crea el entorno virtual. Este paso se hace una sola vez:

```powershell
python -m venv .venv
```

Activa el entorno en cada nueva sesión de PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Para comprobar que está activo, ejecuta:

```powershell
python -c "import sys; print(sys.executable)"
```

La ruta debe terminar en `.venv\Scripts\python.exe`.

### 3. Instalar las dependencias

Con el entorno virtual activo y desde la carpeta del proyecto, ejecuta:

```powershell
python -m pip install -r requirements.txt
```

Este comando instala `pytest` para ejecutar las pruebas del proyecto.

Si también quieres consultar los datos de Madrid con `openmeteo.py`, instala `requests` en el mismo entorno:

```powershell
python -m pip install requests
```

## Ejecutar la aplicación

Desde la carpeta del proyecto, con el entorno virtual activo, ejecuta:

```powershell
python main.py
```

### Ejemplo de registro y consulta

1. Elige `1` para registrar una medición. Introduce estos datos cuando el menú los solicite:

   | Campo | Valor de ejemplo |
   |---|---|
   | Fecha | `2026-11-27` |
   | Zona | `Getafe` |
   | Temperatura | `18` °C |
   | Humedad | `65` % |
   | Velocidad del viento | `12` km/h |
   | Lluvia | `2.5` mm |

2. Cuando aparezca «Registro guardado correctamente», elige `2` y escribe `Getafe`. Entre los resultados debe aparecer la medición de esa fecha con los valores introducidos.
3. Elige `6` para salir. Puedes volver a ejecutar `python main.py` y elegir `3` para consultar el histórico guardado.

## Ejecutar las pruebas

Desde la carpeta que contiene `main.py`, con el entorno virtual activo, ejecuta:

```powershell
python -m pytest -q
```

En esta versión del repositorio todavía falta incorporar los archivos de prueba.
En una copia recién clonada, pytest mostrará `no tests ran`.