"""Operaciones básicas de IPv4, sin librerías de redes.

IP (Internet Protocol): protocolo de internet. Aquí solo se usa la versión 4,
que es una dirección de 32 bits escrita como cuatro números (octetos).

Todo el cálculo se hace con enteros, potencias de 2, listas y cadenas.
No se importa ipaddress ni ninguna librería externa.
"""

# Una dirección IPv4 mide 32 bits (4 octetos de 8 bits).
BITS_IPV4 = 32

# 2^32 - 1 es la dirección 255.255.255.255: los 32 bits en 1.
VALOR_MAXIMO_IPV4 = 2 ** BITS_IPV4 - 1

# La fórmula clásica reserva la dirección de red y la de broadcast,
# así que el máximo de hosts que cabe en todo IPv4 es 2^32 - 2.
HOSTS_MAXIMOS_EN_IPV4 = 2 ** BITS_IPV4 - 2

# Ancho de los títulos en consola. No cambia el cálculo.
ANCHO_LINEA = 72


# ---------------------------------------------------------------------------
# Validación de entrada
# ---------------------------------------------------------------------------

def convertir_a_entero(texto):
    """Convierte un texto a entero positivo.

    Solo acepta dígitos (0-9). Devuelve None si está vacío o trae
    decimales, signo, espacios internos o letras. Así "8" sirve y
    "8.5", "-1" o "dos" se rechazan antes de usarlos en una potencia.
    """
    texto = texto.strip()
    if texto == "":
        return None

    for caracter in texto:
        if caracter not in "0123456789":
            return None

    return int(texto)


def validar_ipv4(texto_ip):
    """Valida una IPv4 en formato decimal punteado.

    Reglas que pide el enunciado:
    1. Exactamente cuatro octetos separados por puntos.
    2. Cada octeto es un entero (sin letras ni decimales).
    3. Cada octeto está entre 0 y 255, porque un octeto son 8 bits.

    Devuelve la lista de cuatro enteros, o None si falla alguna regla.
    "010" se acepta como 10: después de quitar ceros a la izquierda
    sigue siendo un número entre 0 y 255.
    """
    partes = texto_ip.strip().split(".")

    if len(partes) != 4:
        return None

    octetos = []
    for parte in partes:
        valor_octeto = convertir_a_entero(parte)
        if valor_octeto is None or valor_octeto > 255:
            return None
        octetos.append(valor_octeto)

    return octetos


def solicitar_entero(mensaje, minimo=None, maximo=None):
    """Pide un entero por teclado hasta que cumpla el rango indicado.

    Se usa en las dos partes para no repetir el mismo bucle de validación.
    """
    while True:
        numero = convertir_a_entero(input(mensaje))

        if numero is None:
            print("ERROR: ingrese un número entero, sin decimales, signos ni letras.")
            print()
            continue

        fuera_de_rango = False
        if minimo is not None and numero < minimo:
            fuera_de_rango = True
        if maximo is not None and numero > maximo:
            fuera_de_rango = True

        if fuera_de_rango:
            if minimo is not None and maximo is not None:
                print(f"ERROR: el valor debe estar entre {minimo} y {maximo}.")
            elif minimo is not None:
                print(f"ERROR: el valor debe ser mayor o igual que {minimo}.")
            else:
                print(f"ERROR: el valor debe ser menor o igual que {maximo}.")
            print()
            continue

        return numero


def preguntar_si_no(mensaje):
    """Pide una confirmación. Acepta s/si/sí y n/no."""
    while True:
        respuesta = input(mensaje).strip().lower()
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("ERROR: responda s (sí) o n (no).")
        print()


# ---------------------------------------------------------------------------
# Conversión entre texto, octetos y un solo entero
# ---------------------------------------------------------------------------

def ip_a_entero(octetos):
    """Pasa [192, 168, 10, 0] a un entero de 32 bits.

    Cada octeto vale 256 veces más que el de su derecha (256 = 2^8).
    Es el mismo peso que en decimal, donde cada cifra vale 10 veces más.
    Con la dirección hecha un entero, la dirección siguiente es sumar 1
    y un bloque de 32 direcciones es sumar 32.
    """
    entero = 0
    for octeto in octetos:
        entero = entero * 256 + octeto
    return entero


def entero_a_ip(entero):
    """Operación inversa: el entero vuelve a cuatro octetos en texto.

    El residuo de dividir entre 256 es el octeto de la derecha.
    La división entera descarta ese octeto y deja el resto de la dirección.
    Se repite cuatro veces porque la dirección tiene cuatro octetos.
    """
    octetos = []
    for _ in range(4):
        octetos.insert(0, entero % 256)
        entero = entero // 256
    return ".".join(str(octeto) for octeto in octetos)


def entero_a_binario(entero):
    """Muestra los 32 bits agrupados de a 8, que es como se lee una máscara.

    Ejemplo: 255.255.255.224 -> 11111111.11111111.11111111.11100000
    """
    bits = f"{entero:032b}"
    octetos_binarios = []
    # De 8 en 8: cada grupo es un octeto.
    for inicio in range(0, BITS_IPV4, 8):
        octetos_binarios.append(bits[inicio:inicio + 8])
    return ".".join(octetos_binarios)


def formatear_red(direccion_entera, prefijo_cidr=None):
    """Arma el texto de una red. Con prefijo queda como 192.168.10.0/24.

    CIDR (Classless Inter-Domain Routing): enrutamiento entre dominios
    sin clases. El número detrás de la barra es el prefijo: cuántos bits
    de la izquierda identifican a la red.
    """
    texto = entero_a_ip(direccion_entera)
    if prefijo_cidr is None:
        return texto
    return f"{texto}/{prefijo_cidr}"


# ---------------------------------------------------------------------------
# Máscaras y bloques
# ---------------------------------------------------------------------------

def mascara_entera_desde_prefijo(prefijo_cidr):
    """Calcula la máscara como entero a partir del prefijo.

    h = 32 - prefijo son los bits de host (los de la derecha).
    2^32 - 1 tiene los 32 bits en 1.
    2^h - 1 tiene en 1 solamente los bits de host.
    Al restar, los bits de host quedan en 0 y los de red quedan en 1.
    """
    bits_host = BITS_IPV4 - prefijo_cidr
    return VALOR_MAXIMO_IPV4 - (2 ** bits_host - 1)


def prefijo_a_mascara(prefijo_cidr):
    """Pasa un prefijo (/26) a máscara decimal (255.255.255.192)."""
    return entero_a_ip(mascara_entera_desde_prefijo(prefijo_cidr))


def calcular_bits_para_cantidad(cantidad):
    """Devuelve el menor n tal que 2^n >= cantidad.

    En FLSM, n son los bits que se piden prestados a la parte de host.
    En VLSM, n son los bits de host que necesita el bloque.
    Se prueba 2^0, 2^1, 2^2... porque un bloque de direcciones siempre
    mide una potencia de 2: no se puede reservar un trozo de otro tamaño
    sin romper la alineación de la máscara.
    """
    bits = 0
    while 2 ** bits < cantidad:
        bits = bits + 1
    return bits


def calcular_hosts_utilizables(bits_host):
    """Hosts que se pueden asignar a equipos: 2^h - 2.

    De las 2^h direcciones del bloque se reservan dos:
    la primera es la dirección de red (network) y la última es broadcast.
    Por eso el enunciado pide restar 2.
    """
    return 2 ** bits_host - 2


def calcular_direccion_red(ip_entera, prefijo_cidr):
    """Calcula la dirección de red (network) de un bloque.

    El bloque mide 2^h direcciones y siempre empieza en un múltiplo
    de ese tamaño. Restar el residuo de la división apaga los bits de
    host y deja solo los bits de red. Es el mismo resultado que aplicar
    la máscara, hecho con una resta y un módulo.
    """
    tamano_bloque = 2 ** (BITS_IPV4 - prefijo_cidr)
    return ip_entera - (ip_entera % tamano_bloque)


def calcular_broadcast(direccion_red_entera, prefijo_cidr):
    """La dirección de broadcast es la última del bloque.

    Si la red empieza en R y el bloque mide T, el broadcast es R + T - 1.
    Se resta 1 porque R ya cuenta como la primera dirección.
    """
    tamano_bloque = 2 ** (BITS_IPV4 - prefijo_cidr)
    return direccion_red_entera + tamano_bloque - 1


# ---------------------------------------------------------------------------
# Clases tradicionales (classful), usadas para aceptar o rechazar una IP
# ---------------------------------------------------------------------------

def detectar_clase(primer_octeto):
    """Clasifica según el primer octeto, como pide el enunciado.

    Clase A: 1 a 126.   Clase B: 128 a 191.   Clase C: 192 a 223.
    Devuelve None para las que no se subnetean en este trabajo:
    0 (reservada), 127 (loopback), 224-239 (clase D) y 240-255 (clase E).
    El 127 no entra en la clase A: queda un hueco a propósito entre 126 y 128.
    """
    if 1 <= primer_octeto <= 126:
        return "A"
    if 128 <= primer_octeto <= 191:
        return "B"
    if 192 <= primer_octeto <= 223:
        return "C"
    return None


def describir_rechazo(primer_octeto):
    """Explica por qué una dirección no sirve para crear subredes de hosts."""
    if primer_octeto == 0:
        return "Las direcciones 0.x.x.x están reservadas."
    if primer_octeto == 127:
        return "Las direcciones 127.x.x.x son de loopback (se usan para hablar con el propio equipo)."
    if 224 <= primer_octeto <= 239:
        return "Clase D (224 a 239): son direcciones de multicast, no se asignan a hosts."
    return "Clase E (240 a 255): son direcciones experimentales."


# ---------------------------------------------------------------------------
# Presentación en consola
# ---------------------------------------------------------------------------

def imprimir_titulo(texto):
    """Título de una parte del programa."""
    print()
    print("=" * ANCHO_LINEA)
    print(texto)
    print("=" * ANCHO_LINEA)


def imprimir_subtitulo(texto):
    """Título de un bloque de resultados."""
    print()
    print(texto)
    print("-" * ANCHO_LINEA)


def imprimir_tabla(encabezados, filas):
    """Imprime una tabla alineada.

    El ancho de cada columna sale del título o del dato más largo,
    así los valores quedan en columnas aunque cambie la IP.
    """
    cantidad_columnas = len(encabezados)
    anchos = []
    for indice in range(cantidad_columnas):
        anchos.append(len(str(encabezados[indice])))

    for fila in filas:
        for indice in range(cantidad_columnas):
            largo = len(str(fila[indice]))
            if largo > anchos[indice]:
                anchos[indice] = largo

    def formatear_linea(valores):
        celdas = []
        for indice in range(cantidad_columnas):
            texto = str(valores[indice]).ljust(anchos[indice])
            celdas.append(" " + texto + " ")
        return "|" + "|".join(celdas) + "|"

    separador = "+"
    for ancho in anchos:
        separador = separador + ("-" * (ancho + 2)) + "+"

    print(separador)
    print(formatear_linea(encabezados))
    print(separador)
    for fila in filas:
        print(formatear_linea(fila))
    print(separador)


def imprimir_ficha(pares):
    """Imprime una ficha etiqueta: valor y cierra con una línea.

    No abre con otra línea: el subtítulo de arriba ya dibujó la primera,
    y así no quedan dos rayas seguidas entre una ficha y la siguiente.
    """
    ancho_etiqueta = 0
    for etiqueta, _valor in pares:
        if len(etiqueta) > ancho_etiqueta:
            ancho_etiqueta = len(etiqueta)

    for etiqueta, valor in pares:
        print(f"  {etiqueta.ljust(ancho_etiqueta)} : {valor}")
    print("-" * ANCHO_LINEA)
