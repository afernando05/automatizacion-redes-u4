import csv
import json
import os
from datetime import datetime
from dotenv import load_dotenv
from netmiko import ConnectHandler
import requests
from requests.auth import HTTPBasicAuth
import urllib3

# Desactiva advertencias SSL por certificados autofirmados del Sandbox
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Carga credenciales desde variables de entorno (.env)
load_dotenv()
USUARIO = os.getenv("NET_USER")
PASSWORD = os.getenv("NET_PASS")

reporte = []

# Lee el inventario desde CSV e itera sobre cada dispositivo
with open("03-scripts/inventario.csv", mode="r", encoding="utf-8") as archivo:
    lector = csv.DictReader(archivo)
    for equipo in lector:
        host = equipo["ip"]
        nombre = equipo["nombre"]
        registro = {
            "fecha_hora": datetime.now().isoformat(),
            "host": f"{nombre} ({host})",
            "estado_ssh": "No ejecutado",
            "estado_interfaces": "No ejecutado"
        }

        # 1. Prueba de conectividad por SSH con Netmiko
        try:
            dispositivo = {
                "device_type": "cisco_ios",
                "host": host,
                "username": USUARIO,
                "password": PASSWORD,
                "timeout": 10
            }
            with ConnectHandler(**dispositivo) as conn:
                salida_ssh = conn.send_command("show ip interface brief")
                registro["estado_ssh"] = "OK - Conectado"
                registro["estado_interfaces"] = salida_ssh.splitlines()
        except Exception as error_ssh:
            # Si falla SSH, registra el error y continúa sin detener el ciclo
            registro["estado_ssh"] = f"Error SSH: {type(error_ssh).__name__}"

        # 2. Consulta por API RESTCONF con Requests
        try:
            url = f"https://{host}:443/restconf/data/ietf-interfaces:interfaces"
            headers = {"Accept": "application/yang-data+json"}
            resp = requests.get(
                url,
                auth=HTTPBasicAuth(USUARIO, PASSWORD),
                headers=headers,
                verify=False,
                timeout=10
            )

            # Verifica el código HTTP antes de procesar la respuesta
            if resp.status_code == 200:
                datos = resp.json()
                interfaces = datos.get("ietf-interfaces:interfaces", {}).get("interface", [])
                registro["estado_interfaces"] = [
                    {"nombre": i.get("name"), "activa": i.get("enabled")} for i in interfaces
                ]
            else:
                registro["estado_interfaces"] = f"Error HTTP {resp.status_code}"
        except Exception as error_api:
            if registro["estado_interfaces"] == "No ejecutado":
                registro["estado_interfaces"] = f"Error API: {type(error_api).__name__}"

        reporte.append(registro)

# Guarda el resultado final en formato JSON
with open("03-scripts/reporte.json", mode="w", encoding="utf-8") as salida:
    json.dump(reporte, salida, indent=4, ensure_ascii=False)

print("Auditoría finalizada. Reporte guardado en 03-scripts/reporte.json")