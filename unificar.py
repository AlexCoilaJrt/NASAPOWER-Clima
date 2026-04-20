import csv
import glob
import os

def unify_csvs_robust(input_dir, output_file):
    csv_files = glob.glob(os.path.join(input_dir, "*.csv"))
    target_basename = os.path.basename(output_file)
    csv_files = [f for f in csv_files if os.path.basename(f) != target_basename and os.path.basename(f) != "clima_dataset_final.csv"]
    
    if not csv_files:
        print("No se encontraron archivos CSV.")
        return

    expected_header = ['departamento', 'provincia', 'PARAMETER', 'YEAR', 'JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC', 'ANN']
    
    total_files = len(csv_files)
    processed_count = 0
    total_rows = 0

    with open(output_file, 'w', newline='', encoding='utf-8') as fout:
        writer = csv.writer(fout)
        writer.writerow(expected_header)
        
        for file_path in csv_files:
            filename = os.path.basename(file_path)
            # Extraer info del nombre del archivo: DEPARTAMENTO-PROVINCIA.csv
            name_parts = os.path.splitext(filename)[0].split('-')
            if len(name_parts) >= 2:
                dept_filename = name_parts[0]
                prov_filename = "-".join(name_parts[1:])
            else:
                dept_filename = "UNKNOWN"
                prov_filename = name_parts[0]

            with open(file_path, 'r', newline='', encoding='utf-8') as fin:
                # Leemos línea por línea para filtrar metadatos
                lines = fin.readlines()
                
                for line in lines:
                    line = line.strip()
                    if not line: continue
                    
                    # Identificar si es una línea de datos
                    # Las líneas de datos usualmente empiezan con un parámetro conocido o con el nombre del departamento
                    # O simplemente tienen 13+ comas y el segundo elemento es un año (2021-2025)
                    parts = [p.strip() for p in line.split(',')]
                    
                    # Caso 1: Línea con departamento al inicio (Formato procesado)
                    if parts[0] == dept_filename or parts[0] == "departamento":
                        if parts[0] == "departamento": continue # Es cabecera
                        if len(parts) >= 17:
                            writer.writerow(parts[:17])
                            total_rows += 1
                    
                    # Caso 2: Línea con PARAMETER al inicio (Formato Raw)
                    elif parts[0] in ["ALLSKY_SFC_SW_DWN", "PRECTOTCORR", "QV2M", "RH2M", "T2M", "T2M_MAX", "T2M_MIN", "WS2M"]:
                        # Insertamos el departamento y provincia que sacamos del nombre del archivo
                        new_row = [dept_filename, prov_filename] + parts
                        if len(new_row) >= 17:
                            writer.writerow(new_row[:17])
                            total_rows += 1
            
            processed_count += 1

    print(f"Resultado: {total_rows} filas unificadas de {processed_count} archivos.")
    print(f"Archivo estandarizado guardado en: {output_file}")

if __name__ == "__main__":
    unify_csvs_robust('.', 'NASAPOWER_datos_limon.csv')
