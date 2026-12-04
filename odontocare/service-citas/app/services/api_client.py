import os
import requests

# URL del microservicio de usuarios (en Docker usarémos el nombre del contenedor o localhost en local)
USERS_SERVICE_URL = os.getenv('USERS_SERVICE_URL', 'http://localhost:5000')

def verificar_paciente(id_paciente, token):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{USERS_SERVICE_URL}/admin/pacientes/{id_paciente}", headers=headers)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"Error conectando con servicio de usuarios (pacientes): {e}")
        return None

def verificar_doctor(id_doctor, token):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{USERS_SERVICE_URL}/admin/doctores/{id_doctor}", headers=headers)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"Error conectando con servicio de usuarios (doctores): {e}")
        return None

def verificar_centro(id_centro, token):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{USERS_SERVICE_URL}/admin/centros/{id_centro}", headers=headers)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"Error conectando con servicio de usuarios (centros): {e}")
        return None