# Guía Maestra: Pipeline de Datos Climáticos para Deep Learning (LSTM)

Este documento detalla el flujo de trabajo de ingeniería de datos aplicado al conjunto de datos de **NASA POWER**. El objetivo es transformar datos crudos y fragmentados en una serie temporal continua, limpia y enriquecida para el entrenamiento de un modelo **LSTM (Long Short-Term Memory)**.

---

## 🟢 Paso 1: Ingesta y Estandarización (`unificar.py`)

El punto de partida son archivos CSV individuales descargados por provincia. El sistema de archivos original es desordenado y contiene metadatos de la NASA que impiden la lectura directa.

### Proceso Técnico:
1.  **Parsing de Nombres**: Se utiliza lógica de `glob` y `os.path` para iterar sobre cada archivo. El sistema extrae el **Departamento** y la **Provincia** del nombre del archivo (ej. `ANCASH-SANTA.csv`).
2.  **Filtrado de Cabeceras**: Se implementó un lector linea a linea que descarta las primeras ~10-15 líneas de cada archivo (metadatos informativos de la NASA) hasta encontrar la línea de parámetros.
3.  **Consolidación**: Se genera `NASAPOWER_datos_limon.csv`. En este punto, el dataset está en formato **"Ancho"** (una fila por año, con meses de enero a diciembre como columnas individuales).

---

## 🔵 Paso 2: Extracción de Geometría Oculta (`extraer_coords.py`)

La NASA no entrega la latitud y longitud como columnas de datos, sino como texto dentro del encabezado descriptivo de cada archivo.

### Proceso Técnico:
1.  **Regex (Expresiones Regulares)**: Se utiliza el patrón `Latitude\s+(-?\d+\.\d+)\s+Longitude\s+(-?\d+\.\d+)` para buscar coordenadas en las primeras 1500 caracteres de cada archivo fuente.
2.  **Mapeo**: Se crea un diccionario de coordenadas vinculado a cada par (departamento, provincia).
3.  **Enriquecimiento**: Estas coordenadas se inyectan en el dataset principal para permitir análisis de proximidad geoespacial.

---

## 🟠 Paso 3: El "Corazón" del ETL (`etl_climatico.py`)

Para que una LSTM aprenda, necesita que los datos fluyan secuencialmente columna por columna. Aquí ocurre la transformación más compleja.

### A. Transformación a Formato Largo (Tidy Data)
- Se utiliza `pd.melt` para convertir las columnas `JAN`, `FEB`, `MAR`, etc., en una sola variable llamada `MONTH_NAME` y sus valores en `VALUE`.
- De esta forma, una fila que representaba 1 año se convierte en **12 filas individuales**, una por cada mes.

### B. Pivoteo de Parámetros
- El dataset original tenía una fila para temperatura, una para viento, etc.
- Se aplicó un `unstack` sobre la columna `PARAMETER`. Ahora, cada parámetro climático (`T2M`, `PRECTOTCORR`, `WS2M`, etc.) es una **columna independiente**. Esto es vital para que la red neuronal reciba múltiples "features" (características) al mismo tiempo.

### C. Limpieza Total y Tratamiento de Nulos
1.  **Identificación de Flags**: Los valores `-999.0` (indicador de error de sensor de NASA) se convierten en `NaN`.
2.  **Interpolación Lineal**: 
    - *Lógica*: No usamos la media porque destruiría la tendencia. Usamos `interpolate(method='linear')`. 
    - *Efecto*: Si falta el dato de Febrero, el sistema traza una línea entre Enero y Marzo para estimarlo, manteniendo la coherencia de la serie temporal.
3.  **Manejo de Extremos**: Se aplican `ffill` (llenado hacia adelante) y `bfill` (llenado hacia atrás) para asegurar que ningún registro quede vacío.

### D. Ingeniería de Características Cíclicas (Lógica LSTM)
Las redes neuronales tienen dificultades con el tiempo lineal (donde el mes 12 está numéricamente lejos del mes 1). 
- **Matemática aplicada**: 
  - `month_sin = sen(2 * π * mes / 12)`
  - `month_cos = cos(2 * π * mes / 12)`
- **Resultado**: El tiempo ahora es un **círculo unitario**. Diciembre y Enero están físicamente cerca en el espacio de características del modelo, permitiendo aprender patrones estacionales.

---

## 🔴 Paso 4: Reparación Ortográfica y Geo-limpieza (`reparar_dataset.py`)

Los nombres de las provincias peruanas suelen venir con errores de codificación (ej. `MARANON` en lugar de `MARAÑÓN`).

### Proceso Técnico:
1.  **Normalización**: Conversión total a `UPPERCASE` y eliminación de espacios en blanco residuales.
2.  **Mapeo de Corrección**: Se implementó un diccionario (`typo_map`) para corregir inconsistencias críticas (ej. `ANGARES` -> `ANGARAES`).
3.  **Validación Geoespacial**: Se cruza el dataset contra una base de datos oficial de 196 provincias para asegurar que ninguna provincia se pierda por un error de digitación en el archivo original.

---

## 🟣 Paso 5: Validación mediante EDA (`eda_climatico.py`)

Antes de entrenar, se verifica la "salud" de la data mediante gráficos estadísticos guardados en el proyecto.

1.  **Matriz de Correlación (`correlation_matrix.png`)**: 
    - Permite ver si hay redundancia (colinealidad). Si dos variables están altamente correlacionadas, el modelo podría confundirse.
    - Validamos que la Temperatura Máxima (`T2M_MAX`) y Mínima (`T2M_MIN`) tengan coherencia entre sí.
2.  **Series de Tiempo (`time_series_example.png`)**: 
    - Verificación visual de que no existan picos imposibles (outliers) generados por errores de sensores o de interpolación.

---

## 🏁 Resultado Final: `clima_dataset_final.csv`

El dataset final es una matriz de **[N Registros x 15 Columnas]**, donde cada fila representa un paso de tiempo único por provincia, con coordenadas geográficas, 8 variables climáticas independientes y codificación estacional cíclica.

**La data está lista para el escalamiento (`StandardScaler`) y la creación de ventanas de tiempo (`Windowing`) para la red neuronal.**
