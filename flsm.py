#subnetting FLSM mascara de longitud fija (todas las subredes tienen la misma máscara y tamaño)

from utilidades_ipv4 import (
    validar_ipv4, convertir_a_entero, ip_a_entero, entero_a_ip,
    prefijo_a_mascara, calcular_direccion_red,
    calcular_bits_para_cantidad, calcular_hosts_utilizables, BITS_IPV4
)

#prefijo por defecto de cada clase (classful)
PREFIJO_POR_CLASE = {"A": 8, "B": 16, "C": 24}

CANTIDAD_MINIMA_SUBREDES = 4
CANTIDAD_MAXIMA_SUBREDES = 8

#CLASIFICACIÓN

def detectar_clase(primer_octeto):
    """clasifica según el primer octeto, con los rangos de la
    evaluación. devuelve 'A', 'B', 'C' o none si no es utilizable
    (0, 127, clase D y clase E)"""
    if 1 <= primer_octeto <= 126:
        return "A"
    if 128 <= primer_octeto <= 191:
        return "B"
    if 192 <= primer_octeto <= 223:
        return "C"
    return None


def describir_rechazo(primer_octeto):
    """explica por qué se rechazó una dirección"""
    if primer_octeto == 0:
        return "las direcciones 0.x.x.x están reservadas"
    if primer_octeto == 127:
        return "las direcciones 127.x.x.x son de loopback"
    if 224 <= primer_octeto <= 239:
        return "clase D: direcciones de multicast"
    return "clase E: direcciones experimentales"


# ENTRADA DE DATOS

#funcion que pide la dirección IP hasta que sea válida y de clase A, B o C
def pedir_direccion_flsm():
    """pide la IP hasta que sea válida y de clase A, B o C.
    devuelve (octetos, clase)"""
    #bucle que pide la dirección IP hasta que sea válida y de clase A, B o C
    while True:
        texto_ip = input("dirección IPv4 (ej. 192.168.10.0): ")
        octetos = validar_ipv4(texto_ip)

        if octetos is None:
            print("ERROR: use cuatro octetos entre 0 y 255 "
                  "separados por puntos.\n")
            continue

        clase = detectar_clase(octetos[0])
        if clase is None:
            print("ERROR: la dirección no corresponde a una dirección válida "
                  "para este ejercicio")
            print("       " + describir_rechazo(octetos[0]))
            print("       solo se permiten direcciones de clase A, B o C\n")
            continue

        return octetos, clase
    
#funcion que pide la cantidad de subredes hasta recibir un entero de 4 a 8
def pedir_cantidad_subredes_flsm():
    """pide la cantidad de subredes hasta recibir un entero de 4 a 8"""
    while True:
        texto = input("Cantidad de subredes (4 a 8): ")
        cantidad = convertir_a_entero(texto)

        if cantidad is None:
            print("ERROR: Debe ingresar un número entero (sin decimales ni letras)\n")
        elif cantidad < CANTIDAD_MINIMA_SUBREDES or cantidad > CANTIDAD_MAXIMA_SUBREDES:
            print("ERROR: La cantidad debe estar entre 4 y 8\n")
        else:
            return cantidad


#GENERACIÓN DE SUBREDES

def generar_subredes_flsm(red_base_entera, nuevo_prefijo, cantidad_solicitada):
    """genera las subredes una tras otra. como todas miden lo mismo,
    la subred número k empieza en: red_base + k * direcciones_por_subred"""
    bits_host = BITS_IPV4 - nuevo_prefijo
    direcciones_por_subred = 2 ** bits_host
    subredes = []

    #bucle para generar cada subred, calculando red, primera IP, última IP y broadcast
    for indice in range(cantidad_solicitada):
        direccion_red = red_base_entera + indice * direcciones_por_subred
        direccion_broadcast = direccion_red + direcciones_por_subred - 1
        subredes.append({
            "numero": indice + 1,
            "red": direccion_red,
            "primera_ip": direccion_red + 1,          #primera tras el network ID
            "ultima_ip": direccion_broadcast - 1,     #última antes del broadcast
            "broadcast": direccion_broadcast,
        })
    #retornar la lista de subredes generadas
    return subredes


# SALIDA
"""#funcion que muestra un resumen de la operación FLSM, con clase, máscara, red base,
cantidad de subredes, bits prestados, nueva máscara y hosts por subred"""
def mostrar_resumen_flsm(clase, prefijo_original, cantidad_solicitada,
                         bits_prestados, nuevo_prefijo, red_base_entera):
    #calcula bits de host y direcciones por subred, y muestra un resumen de la operación
    bits_host = BITS_IPV4 - nuevo_prefijo
    direcciones_por_subred = 2 ** bits_host

    print("\n" + "=" * 40)
    print("RESULTADO FLSM")
    print("=" * 40)
    print(f"\nClase detectada: Clase {clase}")
    print(f"Máscara por defecto: {prefijo_a_mascara(prefijo_original)} (/{prefijo_original})")
    print(f"Red base utilizada: {entero_a_ip(red_base_entera)}/{prefijo_original}")
    print(f"\nSubredes solicitadas: {cantidad_solicitada}")
    print(f"Bits prestados: {bits_prestados}  (2^{bits_prestados} = {2 ** bits_prestados} >= {cantidad_solicitada})")
    print(f"Capacidad generada: {2 ** bits_prestados} subredes")
    print(f"Subredes mostradas: {cantidad_solicitada}")
    print(f"\nNueva máscara: {prefijo_a_mascara(nuevo_prefijo)} (/{nuevo_prefijo})")
    print(f"Bits de host: {bits_host}")
    print(f"Direcciones por subred: {direcciones_por_subred}")
    print(f"Hosts útiles por subred: {calcular_hosts_utilizables(bits_host)}"
          "  (se restan Network ID y Broadcast)")

#funcion que muestra el detalle de cada subred generada, con red, primera IP, última IP y broadcast
def mostrar_detalle_subredes(subredes):
    print("\n" + "-" * 40)
    print("DETALLE DE SUBREDES")
    print("-" * 40)
    for subred in subredes:
        print(f"\nSubred {subred['numero']}")
        print(f"Red:       {entero_a_ip(subred['red'])}")
        print(f"Inicio:    {entero_a_ip(subred['primera_ip'])}")
        print(f"Fin:       {entero_a_ip(subred['ultima_ip'])}")
        print(f"Broadcast: {entero_a_ip(subred['broadcast'])}")

# PROGRAMA DE LA OPCIÓN FLSM
def ejecutar_flsm():
    print("\n" + "=" * 40)
    print("SUBNETTING FLSM")
    print("=" * 40 + "\n")

    #pedir la dirección IP y la cantidad de subredes al usuario
    octetos, clase = pedir_direccion_flsm()
    cantidad_solicitada = pedir_cantidad_subredes_flsm()

    # Máscara por defecto y red base de la clase (se ponen en 0 los bits de host)
    prefijo_original = PREFIJO_POR_CLASE[clase]
    red_base_entera = calcular_direccion_red(ip_a_entero(octetos), prefijo_original)

    # Se piden prestados n bits de host tal que 2^n >= subredes
    bits_prestados = calcular_bits_para_cantidad(cantidad_solicitada)
    nuevo_prefijo = prefijo_original + bits_prestados

    subredes = generar_subredes_flsm(red_base_entera, nuevo_prefijo, cantidad_solicitada)

    mostrar_resumen_flsm(clase, prefijo_original, cantidad_solicitada,
                         bits_prestados, nuevo_prefijo, red_base_entera)
    mostrar_detalle_subredes(subredes)
