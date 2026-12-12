from validador_ip import es_ip_valida


def test_ip_valida():
    """Prueba 1: Dirección IPv4 bien formada."""
    assert es_ip_valida("192.168.10.1") is True


def test_ip_fuera_de_rango():
    """Prueba 2: Octeto fuera de rango (260 > 255)."""
    assert es_ip_valida("10.0.12.260") is False


def test_cadena_sin_formato_ip():
    """Prueba 3: Texto sin estructura de dirección IP."""
    assert es_ip_valida("no-es-una-ip") is False
    