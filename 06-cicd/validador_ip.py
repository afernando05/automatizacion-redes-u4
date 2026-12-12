import ipaddress


def es_ip_valida(ip_str: str) -> bool:
    """Valida si una cadena corresponde a una dirección IPv4 válida."""
    try:
        ipaddress.IPv4Address(ip_str)
        return True
    except ValueError:
        return False
    