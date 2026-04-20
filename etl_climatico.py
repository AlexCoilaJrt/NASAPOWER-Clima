import pandas as pd
import numpy as np
import os

def ejecutar_etl_climatico(input_file, output_file):
    print(f"Leyendo archivo unificado: {input_file}...")
    df = pd.read_csv(input_file)

    # 0. Limpieza: Filtrar filas que son metadatos (evitar errores de cabeceras repetidas)
    # Convertimos YEAR a numérico, las filas que no son números se vuelven NaN
    df['YEAR'] = pd.to_numeric(df['YEAR'], errors='coerce')
    # Eliminamos filas donde YEAR o departamento sean nulos o metadatos
    df = df.dropna(subset=['YEAR', 'departamento'])
    df = df[df['departamento'].str.contains('NASA/POWER|PARAMETER|-END') == False]
    
    # Aseguramos que el año sea de 4 dígitos (por si hay años como '21' en lugar de '2021')
    df['YEAR'] = df['YEAR'].apply(lambda x: int(x + 2000) if x < 100 else int(x))

    # 1. Melt: Pasamos de formato ancho a formato largo
    month_cols = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
    
    # Aseguramos que las columnas de meses sean numéricas (importante para el pivoteo posterior)
    for col in month_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    print("Transformando meses a formato de serie temporal...")
    df_long = df.melt(id_vars=['departamento', 'provincia', 'PARAMETER', 'YEAR'],
                      value_vars=month_cols,
                      var_name='MONTH_NAME',
                      value_name='VALUE')

    # Mapeo de meses a números
    month_map = {m: i+1 for i, m in enumerate(month_cols)}
    df_long['MONTH_NUM'] = df_long['MONTH_NAME'].map(month_map)

    # Crear columna de fecha (Asegurando formato YYYY-MM-DD)
    # Usamos format='%Y-%m-%d' para evitar ambigüedades
    df_long['DATE_STR'] = df_long['YEAR'].astype(str) + '-' + df_long['MONTH_NUM'].astype(str).str.zfill(2) + '-01'
    df_long['DATE'] = pd.to_datetime(df_long['DATE_STR'])

    # 2. Manejo de valores faltantes (-999.0)
    # Los reemplazamos por NaN para que Pandas pueda trabajar con ellos
    df_long['VALUE'] = df_long['VALUE'].replace(-999.0, np.nan)

    # 3. Pivoteo: Convertir PARÁMETROS en columnas independientes
    print("Pivotando parámetros climáticos a columnas independientes...")
    # Usamos set_index y unstack para pivotar, es más explícito que pivot_table
    df_pivoted = df_long.set_index(['departamento', 'provincia', 'DATE', 'PARAMETER'])['VALUE'].unstack('PARAMETER').reset_index()

    # Aseguramos el orden temporal por ubicación
    df_pivoted = df_pivoted.sort_values(['departamento', 'provincia', 'DATE'])

    # 4. Imputación de nulos (Interpolación Lineal por Provincia/Departamento)
    print("Realizando imputación de valores faltantes...")
    # Definimos columnas numéricas climáticas
    cols_climaticas = ['ALLSKY_SFC_SW_DWN', 'PRECTOTCORR', 'QV2M', 'RH2M', 'T2M', 'T2M_MAX', 'T2M_MIN', 'WS2M']
    
    # Imputamos usando un transform que es más seguro para mantener columnas
    for col in cols_climaticas:
        df_pivoted[col] = df_pivoted.groupby(['departamento', 'provincia'])[col].transform(lambda x: x.interpolate(method='linear').ffill().bfill())

    # 5. Ingeniería de Features: Seno y Coseno del Mes (Ciclicidad)
    print("Generando características cíclicas (Seno/Coseno) para el mes...")
    df_pivoted['month_sin'] = np.sin(2 * np.pi * df_pivoted['DATE'].dt.month / 12)
    df_pivoted['month_cos'] = np.cos(2 * np.pi * df_pivoted['DATE'].dt.month / 12)

    # 6. Guardar el dataset listo para el modelo
    print(f"Guardando dataset procesado en: {output_file}")
    df_pivoted.to_csv(output_file, index=False)
    print("ETL completado con éxito.")
    
    return df_pivoted

if __name__ == "__main__":
    input_path = 'NASAPOWER_datos_limon.csv'
    output_path = 'clima_dataset_final.csv'
    
    if os.path.exists(input_path):
        processed_df = ejecutar_etl_climatico(input_path, output_path)
        print("-" * 30)
        print(f"Dataset final: {processed_df.shape[0]} registros y {processed_df.shape[1]} columnas.")
        print(f"Columnas resultantes: {processed_df.columns.tolist()}")
    else:
        print(f"Error: No se encontró el archivo {input_path}")
