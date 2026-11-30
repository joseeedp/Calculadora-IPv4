# ==========================================================
# utilidades_ipv4.py
# Funciones básicas para trabajar con direcciones IPv4 y
# máscaras. Todo se calcula con aritmética simple (sumas,
# divisiones y potencias de 2), sin librerías de redes.
# ==========================================================

BITS_IPV4 = 32
VALOR_MAXIMO_IPV4 = 2 ** 32 - 1   # 255.255.255.255 como número entero


# ----------------------------------------------------------
# VALIDACIONES
# ----------------------------------------------------------

def convertir_a_entero(texto):
    """Convierte un texto a entero positivo.
    Devuelve None si el texto está vacío, tiene decimales,
    signo negativo o letras (solo se aceptan dígitos 0-9)."""
    texto = texto.strip()
    if texto == "":
        return None
    for caracter in texto:
        if caracter not in "0123456789":
            return None
    return int(texto)


def validar_ipv4(texto_ip):
    """Valida una dirección IPv4 en formato decimal punteado.
    Devuelve la lista de 4 octetos (enteros) si es válida,
    o None si no cumple alguna regla."""
    partes = texto_ip.strip().split(".")

    # Regla 1: deben existir exactamente cuatro octetos
    if len(partes) != 4:
        return None

    octetos = []
    for parte in partes:
        # Regla 2: cada octeto debe ser numérico
        valor_octeto = convertir_a_entero(parte)
        if valor_octeto is None:
            return None
        # Regla 3: cada octeto debe estar entre 0 y 255
        if valor_octeto > 255:
            return None
        octetos.append(valor_octeto)
    return octetos


# ----------------------------------------------------------
# CONVERSIÓN DE DIRECCIONES
# ----------------------------------------------------------

def ip_a_entero(octetos):
    """Convierte [192, 168, 10, 0] en un número entero.
    Cada octeto vale 256 veces más que el siguiente (base 256),
    igual que en el sistema decimal cada cifra vale 10 veces más.
    Con enteros, 'la siguiente dirección' es simplemente sumar 1."""
    entero = 0
    for octeto in octetos:
        entero = entero * 256 + octeto
    return entero


def entero_a_ip(entero):
    """Operación inversa: convierte un entero en texto punteado.
    Se extrae el último octeto con el residuo (% 256) y se
    descarta con la división entera (// 256)."""
    octetos = []
    for _ in range(4):
        octetos.insert(0, entero % 256)
        entero = entero // 256
    return ".".join(str(octeto) for octeto in octetos)


# ----------------------------------------------------------
# MÁSCARAS
# ----------------------------------------------------------

def prefijo_a_mascara(prefijo_cidr):
    """Convierte un prefijo (/26) a máscara decimal (255.255.255.192).
    La máscara tiene 'prefijo' bits en 1 seguidos de 'bits_host'
    bits en 0. Si todos los bits valen 1 (2^32 - 1) y restamos
    los bits de host en 1 (2^bits_host - 1), quedan en 0 solo
    los bits de host."""
    bits_host = BITS_IPV4 - prefijo_cidr
    mascara_entera = VALOR_MAXIMO_IPV4 - (2 ** bits_host - 1)
    return entero_a_ip(mascara_entera)


def mascara_a_prefijo(texto_mascara):
    """Convierte una máscara decimal a prefijo CIDR probando los
    33 prefijos posibles (0 a 32). Devuelve None si la máscara
    no es válida (por ejemplo 255.0.255.0)."""
    for prefijo_cidr in range(BITS_IPV4 + 1):
        if prefijo_a_mascara(prefijo_cidr) == texto_mascara.strip():
            return prefijo_cidr
    return None


# ----------------------------------------------------------
# CÁLCULOS DE BLOQUES
# ----------------------------------------------------------

def calcular_bits_para_cantidad(cantidad):
    """Devuelve el menor n tal que 2^n >= cantidad.
    Se usa tanto para bits prestados (FLSM) como para
    bits de host (VLSM)."""
    bits = 0
    while 2 ** bits < cantidad:
        bits += 1
    return bits


def calcular_hosts_utilizables(bits_host):
    """Hosts = 2^bits_host - 2, porque la primera dirección es el
    Network ID y la última es el Broadcast."""
    return 2 ** bits_host - 2


def calcular_direccion_red(ip_entero, prefijo_cidr):
    """Calcula el Network ID. Un bloque tiene 2^bits_host direcciones
    y empieza en un múltiplo de ese tamaño, así que basta restar
    el residuo de la división entre el tamaño del bloque."""
    tamano_bloque = 2 ** (BITS_IPV4 - prefijo_cidr)
    return ip_entero - (ip_entero % tamano_bloque)


def calcular_broadcast(direccion_red_entera, prefijo_cidr):
    """El Broadcast es la última dirección del bloque."""
    tamano_bloque = 2 ** (BITS_IPV4 - prefijo_cidr)
    return direccion_red_entera + tamano_bloque - 1
