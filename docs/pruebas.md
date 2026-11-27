# Pruebas de la aplicación climática

## Alertas de calor, viento y lluvia

El archivo `tests/test_alertas.py` contiene 9 pruebas. Para cada tipo de alerta se comprueban tres casos:

| Alerta | Umbral | Por debajo → `False` | Igual → `False` | Por encima → `True` |
|---|---:|---:|---:|---:|
| Calor | 40 | 39 | 40 | 41 |
| Viento | 80 | 79 | 80 | 81 |
| Lluvia | 50 | 49 | 50 | 51 |

Para ejecutar solo estas pruebas desde la raíz del proyecto, usa `python -m pytest tests/test_alertas.py -v`.

## Almacenamiento en JSON y detección de duplicados

El archivo `tests/test_almacenamiento.py` contiene 17 casos. Las pruebas de lectura y escritura usan una carpeta temporal para proteger el JSON real del proyecto.

| Situación | Resultado esperado |
|---|---|
| El archivo todavía no existe | `cargar_datos()` devuelve una lista vacía. |
| Se guardan datos válidos | `guardar_datos()` devuelve `True` y el JSON contiene los registros enviados. |
| Se carga un JSON válido | Se recuperan los mismos registros que contiene el archivo. |
| Se carga el histórico, se añade un registro y se vuelve a guardar | Al leer el archivo aparecen tanto el registro anterior como el nuevo. |
| El archivo contiene texto que no es JSON válido | La lectura genera `JSONDecodeError` y el contenido original se conserva. |
| El JSON tiene una estructura incorrecta | La lectura genera `ValueError`. Se comprueban cuatro casos, entre ellos una fecha numérica y un registro sin zona. |
| Se busca un duplicado | Deben coincidir la fecha y la zona. Para la zona se ignoran las mayúsculas y los espacios al principio y al final. Una lista vacía devuelve `False`. |
| Se intenta guardar un conjunto, `NaN` o infinito | El guardado devuelve `False`, el archivo anterior queda intacto y no queda ningún archivo `.tmp`. |

Para ejecutar estas pruebas desde la raíz del proyecto, usa `python -m pytest tests/test_almacenamiento.py -v`.

## Validación de fechas

El archivo `tests/test_fecha.py` contiene 5 pruebas. Las cuatro primeras comprueban `validar_fecha()` y la última comprueba `pedir_fecha()`, la función del menú que solicita la fecha.

| Entrada | Resultado esperado |
|---|---|
| `2026-11-25` | Se acepta. La fecha existe y cumple el formato `AAAA-MM-DD`. |
| `2026-02-30` | Se rechaza. Febrero no tiene día 30. |
| `25/11/2026` | Se rechaza. El formato esperado es `AAAA-MM-DD`. |
| `2026-1-2` | Se rechaza. El mes y el día deben tener dos dígitos. |
| Primero `2026-1-2` y después `2026-01-02` | El menú vuelve a pedir la fecha tras el primer intento y devuelve `2026-01-02`. |

La última prueba usa `monkeypatch` para simular las dos respuestas del usuario al ejecutar `input()`.

Para ejecutar estas pruebas desde la raíz del proyecto, usa `python -m pytest tests/test_fecha.py -v`.

## Validación de humedad

El archivo `tests/test_validaciones.py` contiene 2 pruebas de `validar_humedad()`:

| Humedad | Resultado esperado |
|---|---|
| 65 % | Se acepta. La función devuelve `True`. |
| 110 % | Se rechaza porque supera el 100 %. La función devuelve `False`. |

Para ejecutar solo estas pruebas, usa `python -m pytest tests/test_validaciones.py -v`.

## Ejecutar todas las pruebas

Con el entorno virtual activo, ejecuta `python -m pytest -q` desde la raíz del proyecto.