# Proyecto-1-app-clim-tica-python
Proyecto de clase para crear una web climática en un entorno de aprendizaje. Aplicación de terminal (MVP) para digitalizar, validar y consultar datos meteorológicos de estaciones manuales en parques históricos y huertos urbanos, evitando el "apagón de datos" y facilitando alertas rápidas a los departamentos de Obras y Movilidad[cite: 1, 2].

## Contexto y problema

El Ayuntamiento cuenta con estaciones automáticas, pero parte de la red urbana depende aún de mediciones manuales enviadas en partes de papel al final de la jornada. Esto provoca retrasos y errores de formato que dificultan:

- Centralizar las mediciones de distintos distritos.
- Detectar errores humanos o valores imposibles antes de guardar (por ejemplo, temperaturas extremas incoherentes o humedades fuera de rango).
- Identificar situaciones de riesgo (calor, viento o lluvia) para activar protocolos.
- Mantener un histórico fiable para consultar por zona y comparar anomalías.

## Estructura del proyecto

- `main.py`: Punto de entrada y menú principal por consola.
- `validaciones.py`: Validación de tipos, rangos y formatos de datos.
- `almacenamiento.py`: Lectura y escritura de registros en JSON.
- `alertas.py`: Lógica de alertas climáticas.
- `data/`: Almacenamiento de datos locales.
- `tests/`: Pruebas del proyecto.

## Instalación y puesta en marcha

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/Keyd10/Proyecto-1-app-clim-tica-python.git](https://github.com/Keyd10/Proyecto-1-app-clim-tica-python.git)
   cd Proyecto-1-app-clim-tica-python
