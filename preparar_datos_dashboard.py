import pandas as pd
import json
import os

def preparar_datos_dashboard():
    print("Iniciando preparación de datos para el dashboard...")
    
    # 1. Cargar datos climáticos
    df_clima = pd.read_csv('clima_dataset_final.csv')
    
    # 2. Cargar coordenadas (del historial de descarga)
    # RUTA: C:\Users\alexc\.gemini\antigravity\brain\834cd8e8-672b-4b10-a576-515be3bf10fb\.system_generated\steps\302\content.md
    # Como es un archivo temporal, mejor lo leemos y limpiamos
    coords_path = r'C:\Users\alexc\.gemini\antigravity\brain\834cd8e8-672b-4b10-a576-515be3bf10fb\.system_generated\steps\302\content.md'
    
    # Saltar las primeras 4 líneas de metadatos del sistema (Source: ...)
    df_coords = pd.read_csv(coords_path, skiprows=4)
    
    # Limpiamos nombres de columnas (quitar espacios si los hay)
    df_coords.columns = df_coords.columns.str.strip()
    
    # 3. Mergear
    print("Combinando climas con coordenadas...")
    # Aseguramos que los nombres coincidan en mayúsculas
    df_clima['provincia'] = df_clima['provincia'].str.upper()
    df_coords['provincia'] = df_coords['provincia'].str.upper()
    
    # El archivo de coordenadas tiene 196 provincias, nuestro dataset tiene 102
    df_merged = pd.merge(df_clima, df_coords[['provincia', 'latitude', 'longitude', 'departamento']], 
                         on=['provincia'], how='left', suffixes=('', '_coord'))
    
    # 4. Estructurar para JSON
    # Queremos un objeto donde cada llave sea la provincia y contenga sus coordenadas y su serie de tiempo
    dashboard_data = {}
    
    for (prov, dept), group in df_merged.groupby(['provincia', 'departamento']):
        # Tomamos la primera coord encontrada para la provincia
        lat = group['latitude'].iloc[0]
        lon = group['longitude'].iloc[0]
        
        # Serie de tiempo (solo columnas relevantes para no pesar demasiado)
        series = group[['DATE', 'T2M', 'PRECTOTCORR', 'RH2M', 'WS2M']].to_dict(orient='records')
        
        dashboard_data[prov] = {
            'departamento': dept,
            'lat': lat,
            'lon': lon,
            'series': series
        }
    
    # 5. Exportar a JS
    print(f"Exportando {len(dashboard_data)} provincias a data_dashboard.js...")
    with open('data_dashboard.js', 'w', encoding='utf-8') as f:
        f.write("const CLIMATE_DATA = ")
        json.dump(dashboard_data, f, ensure_ascii=False, indent=2)
        f.write(";")
    
    print("Proceso completado.")

if __name__ == "__main__":
    preparar_datos_dashboard()
