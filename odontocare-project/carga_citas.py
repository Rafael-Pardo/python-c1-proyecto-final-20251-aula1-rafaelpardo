import csv
import os
import requests

CITAS_SERVICE_URL = os.getenv("CITAS_SERVICE_URL", "http://localhost:5002/api/citas")

def cargar_citas_csv(ruta_csv="datos_citas.csv"):
    if not os.path.exists(ruta_csv):
        print(f"❌ No se encontró el archivo {ruta_csv}")
        return

    print(f"📂 Leyendo citas desde {ruta_csv}...")

    with open(ruta_csv, mode="r", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        
        for fila in lector:
            payload = {
                "fecha": fila["fecha"],
                "motivo": fila["motivo"],
                "estado": fila["estado"],
                "id_paciente": int(fila["id_paciente"]),
                "id_doctor": int(fila["id_doctor"]),
                "id_centro": int(fila["id_centro"]),
                "id_usuario_registro": int(fila["id_usuario_registro"])
            }

            try:
                response = requests.post(CITAS_SERVICE_URL, json=payload)
                
                if response.status_code == 201:
                    print(f"✅ Cita creada con éxito: {fila['fecha']} (Doctor ID: {fila['id_doctor']})")
                elif response.status_code == 400:
                    # Capturamos el mensaje que manda el backend si ya existe el conflicto
                    error_msg = response.json().get("mensaje", "Conflicto de horario")
                    print(f"⚠️ Omitida: {error_msg}")
                else:
                    print(f"❌ Error al crear cita: Código {response.status_code} -> {response.text}")

            except requests.exceptions.ConnectionError:
                print("❌ Error de conexión: Asegúrate de que el microservicio de citas esté encendido.")
                break

if __name__ == "__main__":
    print("--- INICIANDO CARGA DE CITAS DE PRUEBA ---")
    cargar_citas_csv()
    print("--- CARGA DE CITAS FINALIZADA ---")