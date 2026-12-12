import os
from dotenv import load_dotenv
import requests
from requests.auth import HTTPBasicAuth
import urllib3

# Desactiva advertencias SSL por el certificado autofirmado del Sandbox
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Carga credenciales desde el archivo .env
load_dotenv()
USUARIO = os.getenv("NET_USER", "developer")
PASSWORD = os.getenv("NET_PASS", "C1sco12345")

# URL del datastore running para GigabitEthernet1 en el Catalyst 8000v del Sandbox
URL = (
    "https://10.10.20.48:443/restconf/data/"
    "ietf-interfaces:interfaces/interface=GigabitEthernet1"
)
headers = {
    "Accept": "application/yang-data+json"
}

try:
    # Realiza la petición HTTP GET con autenticación básica y cabecera Accept
    response = requests.get(
        URL,
        auth=HTTPBasicAuth(USUARIO, PASSWORD),
        headers=headers,
        verify=False,
        timeout=15
    )

    # Verifica el código de estado HTTP antes de procesar la respuesta
    response.raise_for_status()

    # Extrae el objeto de la interfaz (maneja respuesta en lista o diccionario)
    iface_data = response.json().get("ietf-interfaces:interface", {})
    datos = iface_data[0] if isinstance(iface_data, list) and iface_data else iface_data

    # Extrae nombre, dirección IP y estado desde el JSON devuelto
    nombre = datos.get("name", "Desconocido")
    estado = "Activa" if datos.get("enabled") else "Inactiva"
    direcciones = datos.get("ietf-ip:ipv4", {}).get("address", [])
    ip = direcciones[0].get("ip") if direcciones else "Sin IP asignada"

    print(f"Interfaz: {nombre}")
    print(f"Dirección IP: {ip}")
    print(f"Estado: {estado}")

except requests.exceptions.HTTPError as err:
    print(f"Error HTTP al consultar RESTCONF: {err}")
except Exception as err:
    print(f"Error de conexión: {err}")