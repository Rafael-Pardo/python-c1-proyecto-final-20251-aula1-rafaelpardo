import csv
import os
import requests

# URL base del microservicio de usuarios/auth (ajusta el puerto según tu configuración)
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:5001/api/usuarios" )

#Este script se ejecutara en la primera instalacion y sirve para insertar en la tabla usuarios un primer usuario con
#rol de admin. Este usuario sera el que pueda añadir los siguientes usuarios con sus respectivos roles.
#Los datos estan en el fichero datos.csv.
def cargar_datos_csv(ruta_csv="datos.csv"):
    if not os.path.exists(ruta_csv):
        print(f"❌ No se encontró el archivo {ruta_csv}")
        return

    print(f"📂 Leyendo datos desde {ruta_csv}...")

    with open(ruta_csv, mode="r", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        
        for fila in lector:
            username = fila["email"]
            password = fila["password"]
            rol = fila["rol"]
            nombre=fila["nombre"]
            payload = {
                "username": username,
                "rol": rol,
                "password": password,
                "nombre":nombre
            }
            
            try:
                # Realizamos la petición POST al microservicio de usuarios
                response = requests.post(f"{AUTH_SERVICE_URL}/registro", json=payload)
                
                if response.status_code == 201:
                    print(f"✅ Usuario creado con éxito: {username} ({rol})")
                elif response.status_code == 400:
                    print(f"⚠️ El usuario ya existe o hay un error: {username} -> {response.json().get('mensaje', 'Error desconocido')}")
                else:
                    print(f"❌ Error al crear a {username}: Código {response.status_code}")

            except requests.exceptions.ConnectionError:
                print("❌ Error de conexión: Asegúrate de que el microservicio de usuarios/auth esté encendido.")
                break

if __name__ == "__main__":
    print("--- INICIANDO CARGA INICIAL DE ODONTOCARE ---")
    cargar_datos_csv()
    print("--- CARGA INICIAL FINALIZADA ---")
