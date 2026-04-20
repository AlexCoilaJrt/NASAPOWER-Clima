import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def ejecutar_eda(input_file):
    print(f"Iniciando EDA para: {input_file}...")
    df = pd.read_csv(input_file)
    df['DATE'] = pd.to_datetime(df['DATE'])

    # 1. Resumen Estadístico
    print("\nGenerando resumen estadístico...")
    stats = df.describe().transpose()
    print(stats)

    # 2. Análisis de Correlación
    print("\nGenerando matriz de correlación...")
    # Solo variables numéricas, excluyendo lat/long si existieran o fechas
    numeric_cols = ['ALLSKY_SFC_SW_DWN', 'PRECTOTCORR', 'QV2M', 'RH2M', 'T2M', 'T2M_MAX', 'T2M_MIN', 'WS2M']
    corr = df[numeric_cols].corr()

    plt.figure(figsize=(10, 8))
    sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f")
    plt.title("Matriz de Correlación de Variables Climáticas")
    plt.tight_layout()
    plt.savefig('correlation_matrix.png')
    print("Matriz de correlación guardada como 'correlation_matrix.png'.")

    # 3. Visualización de Serie de Tiempo (Ejemplo: AMAZONAS - BAGUA)
    print("\nGenerando gráfica de series temporales de ejemplo...")
    example_loc = df[(df['departamento'] == 'AMAZONAS') & (df['provincia'] == 'BAGUA')].copy()
    example_loc = example_loc.sort_values('DATE')

    fig, ax1 = plt.subplots(figsize=(12, 6))

    ax1.set_xlabel('Fecha')
    ax1.set_ylabel('Temperatura T2M (°C)', color='tab:red')
    ax1.plot(example_loc['DATE'], example_loc['T2M'], color='tab:red', label='Temp T2M')
    ax1.tick_params(axis='y', labelcolor='tab:red')

    ax2 = ax1.twinx()
    ax2.set_ylabel('Precipitación PRECTOTCORR (mm/día)', color='tab:blue')
    ax2.bar(example_loc['DATE'], example_loc['PRECTOTCORR'], color='tab:blue', alpha=0.3, label='Precipit.')
    ax2.tick_params(axis='y', labelcolor='tab:blue')

    plt.title("Evolución de Temperatura y Precipitación en AMAZONAS - BAGUA")
    fig.tight_layout()
    plt.savefig('time_series_example.png')
    print("Gráfica de series temporales guardada como 'time_series_example.png'.")

    # 4. Verificación de Completitud
    print("\nVerificando completitud de datos...")
    expected_records = df['departamento'].nunique() * df['provincia'].nunique() # No es exacto por la jerarquía
    # Mejor: registros por grupo
    records_per_group = df.groupby(['departamento', 'provincia']).size().unique()
    print(f"Registros por ubicación (Meses): {records_per_group}")
    
    null_counts = df.isnull().sum()
    print("Conteo de nulos por columna:")
    print(null_counts)

if __name__ == "__main__":
    if os.path.exists('clima_dataset_final.csv'):
        ejecutar_eda('clima_dataset_final.csv')
    else:
        print("Error: No se encontró el dataset procesado.")
