import sys
import yaml

# 1. Leer y validar la sintaxis del archivo YAML (estado deseado)
try:
    with open("05-iac/estado_deseado.yaml", mode="r", encoding="utf-8") as archivo:
        deseado = yaml.safe_load(archivo)
except yaml.YAMLError as error:
    print(f"Error de sintaxis en el archivo YAML: {error}")
    sys.exit(1)

# 2. Estado real consultado del switch (datos del escenario de la práctica)
estado_real = {
    "vlans": {
        10: "datos",
        30: "invitados"
    },
    "interfaces": {
        "GigabitEthernet0/1": {
            "modo": "access",
            "vlan": 10,
            "ip": "192.168.10.1/24"
        },
        "GigabitEthernet0/2": {
            "modo": "trunk",
            "vlans_permitidas": [10, 20, 99]
        },
        "GigabitEthernet0/3": {
            "estado": "shutdown"
        }
    }
}

desviaciones = []
vlans_deseadas = {v["id"]: v["nombre"] for v in deseado.get("vlans", [])}

# 3. Comparar VLANs elemento por elemento (deseadas vs. reales)
for vlan_id, nombre in vlans_deseadas.items():
    if vlan_id not in estado_real["vlans"]:
        desviaciones.append({
            "elemento": f"VLAN {vlan_id}",
            "esperado": nombre,
            "encontrado": "No existe en el switch"
        })
    elif estado_real["vlans"][vlan_id] != nombre:
        desviaciones.append({
            "elemento": f"VLAN {vlan_id}",
            "esperado": nombre,
            "encontrado": estado_real["vlans"][vlan_id]
        })

# Detectar VLANs extra en el switch que no aparecen en el YAML
for vlan_id, nombre in estado_real["vlans"].items():
    if vlan_id not in vlans_deseadas:
        desviaciones.append({
            "elemento": f"VLAN {vlan_id} (elemento extra)",
            "esperado": "No declarada en YAML",
            "encontrado": f"Existe (nombre: {nombre})"
        })

# Comparar interfaces elemento por elemento
ifaces_deseadas = {i["nombre"]: i for i in deseado.get("interfaces", [])}
for nombre, cfg in ifaces_deseadas.items():
    actual = estado_real["interfaces"].get(nombre)
    if not actual:
        desviaciones.append({
            "elemento": nombre,
            "esperado": cfg,
            "encontrado": "No existe en el switch"
        })
        continue

    if cfg.get("modo") == "trunk":
        if actual.get("vlans_permitidas") != cfg.get("vlans_permitidas"):
            desviaciones.append({
                "elemento": f"{nombre} (vlans_permitidas)",
                "esperado": cfg.get("vlans_permitidas"),
                "encontrado": actual.get("vlans_permitidas")
            })
    elif cfg.get("modo") == "access":
        if actual.get("vlan") != cfg.get("vlan") or actual.get("ip") != cfg.get("ip"):
            desviaciones.append({
                "elemento": nombre,
                "esperado": cfg,
                "encontrado": actual
            })

# Detectar interfaces extra no declaradas en el YAML
for nombre, cfg_real in estado_real["interfaces"].items():
    if nombre not in ifaces_deseadas:
        desviaciones.append({
            "elemento": f"{nombre} (elemento extra)",
            "esperado": "No declarada en YAML",
            "encontrado": cfg_real
        })

# 4. Reportar cada diferencia encontrada
print(f"Total de desviaciones detectadas: {len(desviaciones)}")
for item in desviaciones:
    print(f"- {item['elemento']} | Esperado: {item['esperado']} | Encontrado: {item['encontrado']}")