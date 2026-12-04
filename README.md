# Aplicación climática en Python · Versión 1.0

## Objetivo

Esta aplicación de terminal permite a los técnicos municipales digitalizar las mediciones que recogen en estaciones meteorológicas manuales. Para cada fecha y zona, el técnico registra la temperatura, la humedad, la velocidad del viento y la cantidad de lluvia. La aplicación valida los datos introducidos y guarda las mediciones en un archivo JSON para poder consultar el histórico por zona.
## Contexto y problema

El Ayuntamiento cuenta con estaciones automáticas, pero parte de la red urbana depende aún de mediciones manuales enviadas en partes de papel al final de la jornada. Esto provoca retrasos y errores de formato que dificultan:

- Centralizar las mediciones de distintos distritos.
- Detectar errores humanos o valores imposibles antes de guardar (por ejemplo, temperaturas extremas incoherentes o humedades fuera de rango).
- Identificar situaciones de riesgo (calor, viento o lluvia) para activar protocolos.
- Mantener un histórico fiable para consultar por zona y comparar anomalías.
## Funcionalidades disponibles

| Opción | Función |
|---|---|
| 1. Registrar | Guarda fecha, zona, temperatura, humedad, viento y lluvia. Evita duplicados por fecha y zona. |
| 2. Consultar por zona | Permite elegir la zona por número o nombre y consultar sus mediciones. |
| 3. Consultar histórico local | Muestra las mediciones guardadas y sus alertas. |
| 4. Consultar Open-Meteo | Busca una ciudad y muestra los datos diarios del intervalo de fechas elegido. |
| 5. Modificar | Selecciona un registro y el campo que quieres editar. |
| 6. Borrar | Pide confirmación antes de eliminar el registro seleccionado. |
| 7. Salir | Cierra la aplicación. |

Se aceptan fechas desde el 1 de enero de 2021 hasta hoy, en formato `AAAA-MM-DD`. La temperatura admite de −50 a 50 °C, la humedad de 0 a 100 %, el viento de 0 a 250 km/h y la lluvia de 0 a 800 mm, con ambos extremos incluidos.

Al guardar y consultar mediciones locales, aparecen avisos de calor por encima de 35 °C, calor extremo para trabajadores por encima de 38 °C, viento por encima de 70 km/h y lluvia por encima de 30 mm.

## Estructura del proyecto

| Archivo o carpeta | Función |
|---|---|
| `main.py` | Inicia la aplicación y muestra el menú para registrar, consultar, modificar y borrar mediciones. |
| `validaciones.py` | Comprueba la fecha, la zona y los valores de temperatura, humedad, viento y lluvia. |
| `almacenamiento.py` | Contiene funciones para cargar y guardar registros en JSON y detectar duplicados por fecha y zona. |
| `alertas.py` | Comprueba si una medición supera el umbral indicado para calor, viento o lluvia. |
| `openmeteo.py` | Consulta el histórico de Open-Meteo desde la opción 4 del menú. |
| `data/` | Carpeta donde se guarda el histórico local en `datos_meteorologicos.json`. |
| `requirements.txt` | Lista las dependencias declaradas para instalar con `pip`. |
| `tests/` | Pruebas automáticas de menú, almacenamiento, validaciones, alertas y Open-Meteo. |
| `.gitignore` | Indica a Git qué archivos y carpetas locales debe ignorar, como `.venv/`. |

## Requisitos

- Python 3.12 recomendado. El entorno del proyecto utiliza Python 3.12.10 en Windows, con pip y venv. Las instrucciones siguientes usan PowerShell.
- Git para clonar el repositorio. El proyecto utiliza `requests` al arrancar y `pytest` para las pruebas. Ambas dependencias se instalan desde `requirements.txt`.
- Acceso de lectura al catálogo incluido en `data/zonas_madrid.json` y de escritura en `data/` para el histórico y el registro de actividad `app.log`.
- Conexión a Internet para descargar las dependencias y consultar Open-Meteo. Una vez instalado, el menú local funciona sin conexión.

## Instalación desde cero en Windows

### 1. Instalar Git y Python 3.12

En un equipo con Windows y WinGet, abre PowerShell y ejecuta estos comandos si te faltan Git o Python:

```powershell
winget install --id Git.Git --exact --source winget
winget install --id Python.Python.3.12 --exact --source winget
```

Cierra y vuelve a abrir PowerShell. Comprueba que las dos herramientas están disponibles:

```powershell
git --version
py -3.12 --version
```

### 2. Descargar, instalar y ejecutar la aplicación

Desde la carpeta en la que quieras guardar el proyecto, ejecuta:

```powershell
git clone https://github.com/Keyd10/Proyecto-1-app-clim-tica-python.git
cd Proyecto-1-app-clim-tica-python
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

La instalación se completa cuando aparece el menú de siete opciones. Introduce `7` para salir.

## Ejecutar la aplicación en otra sesión

Abre PowerShell en la carpeta que contiene `main.py` y ejecuta:

```powershell
.\.venv\Scripts\python.exe main.py
```

### Ejemplo de registro y consulta

1. Elige `1` para registrar una medición. Introduce estos datos cuando el menú los solicite:

   | Campo | Valor de ejemplo |
   |---|---|
   | Fecha | `2026-11-27` |
   | Zona | `Madrid` |
   | Temperatura | `18` °C |
   | Humedad | `65` % |
   | Velocidad del viento | `12` km/h |
   | Lluvia | `2.5` mm |

2. Cuando aparezca «Registro guardado correctamente», responde `n` para volver al menú, elige `2` y escribe `Madrid`. Entre los resultados debe aparecer la medición de esa fecha con los valores introducidos.
3. Elige `7` para salir. Puedes volver a ejecutar `.\.venv\Scripts\python.exe main.py` y elegir `3` para consultar el histórico guardado.

## Ejecutar las pruebas

Desde la carpeta que contiene `main.py`, ejecuta:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
