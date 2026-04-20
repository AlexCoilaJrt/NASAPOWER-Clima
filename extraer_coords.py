import pandas as pd
import glob
import os
import re

def ejecutar_extraccion_coords():
    print("Iniciando extracción de coordenadas geográficas...")
    csv_files = glob.glob("*.csv")
    
    # Lista para almacenar los metadatos de ubicación
    ubicaciones = []
    
    # Patrón para extraer latitud y longitud del cabecero de NASA POWER
    pattern = re.compile(r"Latitude\s+(-?\d+\.\d+)\s+Longitude\s+(-?\d+\.\d+)")
    
    for f in csv_files:
        filename = os.path.basename(f)
        # Ignoramos archivos que no son fuentes originales
        if filename in ["clima_dataset_final.csv", "NASAPOWER_datos_limon.csv", "clima_dataset_final_con_coords.csv"]:
            continue
            
        # El nombre del archivo sigue el patrón DEPARTAMENTO-PROVINCIA.csv
        name_parts = os.path.splitext(filename)[0].split('-')
        if len(name_parts) < 2: continue
        
        dept = name_parts[0]
        prov = "-".join(name_parts[1:])
        
        try:
            with open(f, 'r', encoding='utf-8') as fin:
                # Solo necesitamos leer el inicio del archivo donde está el cabecero
                header_content = fin.read(1500) 
                match = pattern.search(header_content)
                if match:
                    lat = float(match.group(1))
                    lon = float(match.group(2))
                    ubicaciones.append({
                        'departamento': dept,
                        'provincia': prov,
                        'latitud': lat,
                        'longitud': lon
                    })
        except Exception as e:
            print(f"Error procesando {filename}: {e}")

    df_coords = pd.DataFrame(ubicaciones).drop_duplicates()
    print(f"Extracción completada. Se encontraron coordenadas para {len(df_coords)} provincias.")
    
    # Cargar el dataset final actual
    print("Integrando coordenadas al dataset final...")
    df_final = pd.read_csv('clima_dataset_final.csv')
    
    # Combinar
    df_merged = pd.merge(df_final, df_coords, on=['departamento', 'provincia'], how='left')
    
    # Guardar versión actualizada
    output_name = 'clima_dataset_final.csv' # Sobrescribimos con la versión rica en datos
    df_merged.to_csv(output_name, index=False)
    print(f"Archivo {output_name} actualizado satisfactoriamente con Lat/Lon.")

if __name__ == "__main__":
    ejecutar_extraccion_coords()
