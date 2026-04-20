import pandas as pd
import os

def reparar_dataset():
    print("Iniciando reparación de coordenadas para el dashboard...")
    
    # 1. Cargar tus datos climáticos
    if not os.path.exists('clima_dataset_final.csv'):
        print("Error: No se encuentra clima_dataset_final.csv")
        return
        
    df = pd.read_csv('clima_dataset_final.csv')

    # 2. Cargar la fuente de coordenadas que descargamos de GitHub
    # Usamos la ruta del historial de descarga que verificamos antes
    coords_path = r'C:\Users\alexc\.gemini\antigravity\brain\834cd8e8-672b-4b10-a576-515be3bf10fb\.system_generated\steps\302\content.md'
    
    if not os.path.exists(coords_path):
        print("Error: No se encuentra la fuente de coordenadas.")
        return
        
    df_coords = pd.read_csv(coords_path, skiprows=4)
    df_coords.columns = df_coords.columns.str.strip()

    # 3. Limpiar y Mergear
    df['provincia'] = df['provincia'].str.upper().str.strip()
    df_coords['provincia'] = df_coords['provincia'].str.upper().str.strip()

    # Corrección de nombres específicos (typos o falta de Ñ/tildes en archivos originales)
    typo_map = {
        'ANGARES': 'ANGARAES',
        'HUAYCABAMBA': 'HUACAYBAMBA',
        'MARANON': 'MARAÑÓN',
        'FERRENAFE': 'FERREÑAFE',
        'DATEM DEL MARANON': 'DATEM DEL MARAÑÓN'
    }
    df['provincia'] = df['provincia'].replace(typo_map)
    # También limpiamos el archivo de coords por si acaso (algunos no tienen tildes)
    df_coords['provincia'] = df_coords['provincia'].replace({'MARAÑON': 'MARAÑÓN', 'DATEM DEL MARAÑON': 'DATEM DEL MARAÑÓN'})

    # Eliminamos columnas de coords viejas o mal formadas
    cols_to_drop = [c for c in ['latitud', 'longitud', 'lat', 'lon'] if c in df.columns]
    df = df.drop(columns=cols_to_drop)

    # Cruzamos con la base de datos de 196 provincias de Perú
    print("Cruzando datos climáticos con base de datos geoespacial...")
    df_final = pd.merge(df, df_coords[['provincia', 'latitude', 'longitude']], on='provincia', how='left')

    # Renombramos a 'lat' y 'lon' para Streamlit
    df_final = df_final.rename(columns={'latitude': 'lat', 'longitude': 'lon'})

    # 4. Guardar
    df_final.to_csv('clima_dataset_final.csv', index=False)
    
    # Verificar nulos resultantes
    nans = df_final['lat'].isna().sum()
    if nans > 0:
        missing_ones = df_final[df_final['lat'].isna()]['provincia'].unique()
        print(f"Advertencia: {len(missing_ones)} provincias no encontraron coordenadas:")
        print(missing_ones)
    else:
        print("¡Éxito! Todas las provincias tienen ahora coordenadas válidas.")

if __name__ == "__main__":
    reparar_dataset()
