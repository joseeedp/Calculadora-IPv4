# Parte 2: Subnetting VLSM (Variable Length Subnet Mask). Cada subred recibe solo el bloque que necesita.

"""Cada requerimiento es un diccionario:
"nombre": nombre de la subred (texto)
"hosts":  hosts solicitados (entero)
y luego se le agregan "prefijo", "direcciones_totales"
y "hosts_disponibles"""

#funciones de utilidad para VLSM
from utilidades_ipv4 import (
    validar_ipv4, convertir_a_entero, ip_a_entero, entero_a_ip,
    prefijo_a_mascara, calcular_direccion_red,
    calcular_bits_para_cantidad, calcular_hosts_utilizables, BITS_IPV4
)

#ENTRADA Y VALIDACIÓN
#funcion que pide la red base con CIDR (ej.
def pedir_red_base():
    """Pide la red base con CIDR (ej. 192.168.10.0/24).
    Devuelve (red_base_entera, prefijo_cidr)."""
    #bucle que pide la red base hasta que sea válida
    while True:
        texto = input("Dirección de red base con CIDR (ej. 192.168.10.0/24): ").strip()
        partes = texto.split("/")

        if len(partes) != 2:
            print("ERROR: Use el formato IP/prefijo, por ejemplo 192.168.10.0/24\n")
            continue

        octetos = validar_ipv4(partes[0])
        if octetos is None:
            print("ERROR: La dirección IPv4 no es válida.\n")
            continue

        prefijo_cidr = convertir_a_entero(partes[1])
        if prefijo_cidr is None or prefijo_cidr > 32:
            print("ERROR: El prefijo CIDR debe ser un entero entre 0 y 32\n")
            continue

        #la IP debe ser el Network ID de su propio prefijo
        direccion_entera = ip_a_entero(octetos)
        red_real = calcular_direccion_red(direccion_entera, prefijo_cidr)
        if direccion_entera != red_real:
            print(f"ERROR: Esa dirección no es una red con /{prefijo_cidr}. "
                  f"El Network ID correcto sería {entero_a_ip(red_real)}/{prefijo_cidr}.\n")
            continue

        return direccion_entera, prefijo_cidr

#funcion que pide la cantidad de subredes requeridas
def pedir_cantidad_requerimientos():
    """Pide la cantidad de subredes requeridas. Debe ser un entero mayor o igual a 1."""
    #bucle que pide la cantidad de subredes hasta que sea un entero mayor o igual a 1
    while True:
        cantidad = convertir_a_entero(input("Cantidad de subredes: "))
        if cantidad is None or cantidad < 1:
            print("ERROR: Debe ser un entero mayor o igual a 1.\n")
        else:
            return cantidad

#funcion que pide los requerimientos de cada subred (nombre y hosts)
def pedir_requerimientos(cantidad_subredes):
    """Pide nombre y hosts de cada subred. Devuelve la lista de diccionarios."""
    requerimientos = []
    #bucle que pide nombre y hosts de cada subred
    for numero in range(1, cantidad_subredes + 1):
        print(f"\nSubred {numero}:")

        nombre = input("  Nombre de subred: ").strip()
        while nombre == "":
            print("  ERROR: El nombre no puede estar vacío.")
            nombre = input("  Nombre de subred: ").strip()

        cantidad_hosts = convertir_a_entero(input("  Cantidad de hosts: "))
        while cantidad_hosts is None or cantidad_hosts < 1:
            print("  ERROR: Los hosts deben ser un entero mayor que 0.")
            cantidad_hosts = convertir_a_entero(input("  Cantidad de hosts: "))

        requerimientos.append({"nombre": nombre, "hosts": cantidad_hosts})
    return requerimientos


#ALGORITMO VLSM
#funcion que devuelve la cantidad de hosts utilizables en un bloque
def obtener_hosts(requerimiento):
    """Clave de ordenamiento: cantidad de hosts del requerimiento."""
    return requerimiento["hosts"]

#funcion que ordena los requerimientos de mayor a menor cantidad de hosts
def ordenar_requerimientos(requerimientos):
    """Ordena de mayor a menor cantidad de hosts. Se asignan primero
    los bloques grandes para que cada bloque quede alineado a su
    tamaño y no se desperdicien direcciones entre bloques."""
    return sorted(requerimientos, key=obtener_hosts, reverse=True)

#funcion que calcula el prefijo necesario para una cantidad de hosts
def calcular_prefijo_vlsm(hosts_solicitados):
    """Calcula el prefijo necesario para una cantidad de hosts:
    direcciones = hosts + 2 (Network ID y Broadcast);
    bits_host = menor n con 2^n >= direcciones; prefijo = 32 - bits_host."""
    direcciones_necesarias = hosts_solicitados + 2
    bits_host = calcular_bits_para_cantidad(direcciones_necesarias)
    return BITS_IPV4 - bits_host

#funcion que calcula el tamaño de bloque y hosts disponibles para cada requerimiento
def calcular_tamano_bloques(requerimientos_ordenados):
    """Agrega a cada requerimiento su prefijo, tamaño de bloque y hosts reales."""
    for requerimiento in requerimientos_ordenados:
        prefijo_cidr = calcular_prefijo_vlsm(requerimiento["hosts"])
        bits_host = BITS_IPV4 - prefijo_cidr
        requerimiento["prefijo"] = prefijo_cidr
        requerimiento["direcciones_totales"] = 2 ** bits_host
        requerimiento["hosts_disponibles"] = calcular_hosts_utilizables(bits_host)

#funcion que valida si los requerimientos caben en la red base
def validar_capacidad(requerimientos_ordenados, prefijo_base):
    """Comprueba que la suma de los bloques quepa en la red base.
    Devuelve (cabe, direcciones_necesarias, capacidad_base)."""
    capacidad_base = 2 ** (BITS_IPV4 - prefijo_base)
    direcciones_necesarias = 0
    for requerimiento in requerimientos_ordenados:
        direcciones_necesarias += requerimiento["direcciones_totales"]
    return direcciones_necesarias <= capacidad_base, direcciones_necesarias, capacidad_base

#funcion que genera las subredes VLSM a partir de los requerimientos ordenados y la red base
def generar_subredes_vlsm(requerimientos_ordenados, red_base_entera, prefijo_base):
    """Asigna los bloques en secuencia. Cada bloque empieza donde
    terminó el anterior (siguiente = broadcast anterior + 1).
    Devuelve la lista de subredes, o None si alguna asignación sale
    del bloque base o no queda alineada."""
    broadcast_base = red_base_entera + 2 ** (BITS_IPV4 - prefijo_base) - 1
    siguiente_direccion = red_base_entera
    subredes = []

#funcion que genera las subredes VLSM a partir de los requerimientos ordenados y la red base
    for requerimiento in requerimientos_ordenados:
        tamano_bloque = requerimiento["direcciones_totales"]
        direccion_red = siguiente_direccion
        direccion_broadcast = direccion_red + tamano_bloque - 1

        #Control 1: el bloque no puede salirse de la red base
        if direccion_broadcast > broadcast_base:
            return None
        #Control 2: un Network ID debe ser múltiplo del tamaño de su bloque
        if direccion_red % tamano_bloque != 0:
            return None

        #Agregar la subred a la lista de subredes
        subredes.append({
            "nombre": requerimiento["nombre"],
            "hosts_solicitados": requerimiento["hosts"],
            "hosts_disponibles": requerimiento["hosts_disponibles"],
            "direcciones_totales": tamano_bloque,
            "prefijo": requerimiento["prefijo"],
            "red": direccion_red,
            "primera_ip": direccion_red + 1,
            "ultima_ip": direccion_broadcast - 1,
            "broadcast": direccion_broadcast,
        })
        siguiente_direccion = direccion_broadcast + 1

    return subredes

#funcion que verifica si las subredes generadas se solapan
def verificar_solapamientos(subredes):
    """Compara cada par de subredes. Dos bloques se solapan si
    cada uno empieza antes de que el otro termine."""
    for i in range(len(subredes)):
        for j in range(i + 1, len(subredes)):
            if (subredes[i]["red"] <= subredes[j]["broadcast"] and
                    subredes[j]["red"] <= subredes[i]["broadcast"]):
                return False
    return True


# SALIDA

#funcion que muestra el orden de asignación de subredes
def mostrar_orden(requerimientos_ordenados):
    print("\nOrden de asignación (mayor a menor):")
    for posicion, requerimiento in enumerate(requerimientos_ordenados, start=1):
        print(f"  {posicion}. {requerimiento['nombre']}: {requerimiento['hosts']} hosts "
              f"+ 2 = {requerimiento['hosts'] + 2} direcciones -> "
              f"bloque de {requerimiento['direcciones_totales']} (/{requerimiento['prefijo']})")

"""funcion que muestra el resultado de la operación VLSM, con nombre de subred, hosts solicitados,
hosts disponibles, direcciones totales, red, máscara, primera IP, última IP y broadcast"""
def mostrar_resultado_vlsm(subredes):
    print("\n" + "=" * 40)
    print("RESULTADO VLSM")
    print("=" * 40)
    for subred in subredes:
        print(f"\nSubred: {subred['nombre']}")
        print(f"Hosts solicitados: {subred['hosts_solicitados']}")
        print(f"Hosts disponibles: {subred['hosts_disponibles']}")
        print(f"Direcciones totales: {subred['direcciones_totales']}")
        print(f"Red: {entero_a_ip(subred['red'])}/{subred['prefijo']}")
        print(f"Máscara: {prefijo_a_mascara(subred['prefijo'])}")
        print(f"Inicio: {entero_a_ip(subred['primera_ip'])}")
        print(f"Fin: {entero_a_ip(subred['ultima_ip'])}")
        print(f"Broadcast: {entero_a_ip(subred['broadcast'])}")

"""funcion que muestra un resumen del bloque base, con red base, direcciones
totales, asignadas, reservadas, libres y próxima dirección libre"""
def mostrar_resumen_vlsm(subredes, red_base_entera, prefijo_base):
    total_bloque = 2 ** (BITS_IPV4 - prefijo_base)
    asignadas = 0
    hosts_utilizables = 0
    for subred in subredes:
        asignadas += subred["direcciones_totales"]
        hosts_utilizables += subred["hosts_disponibles"]
    reservadas = 2 * len(subredes)   # un Network ID y un Broadcast por subred
    libres = total_bloque - asignadas

    print("\n" + "=" * 40)
    print("RESUMEN DEL BLOQUE")
    print("=" * 40)
    print(f"\nRed base: {entero_a_ip(red_base_entera)}/{prefijo_base}")
    print(f"Direcciones totales del bloque: {total_bloque}")
    print(f"Direcciones asignadas a bloques: {asignadas}")
    print(f"  - Reservadas (Network ID + Broadcast): {reservadas}")
    print(f"  - Hosts utilizables: {hosts_utilizables}")
    print(f"Direcciones libres restantes: {libres}")
    if libres > 0:
        print(f"Próxima dirección libre: {entero_a_ip(subredes[-1]['broadcast'] + 1)}")

#PROGRAMA DE LA OPCIÓN VLSM
#funcion que ejecuta el programa de la opción VLSM
def ejecutar_vlsm():
    print("\n" + "=" * 40)
    print("SUBNETTING VLSM")
    print("=" * 40 + "\n")

    #bucle que pide la red base y los requerimientos hasta que sean válidos
    while True:
        red_base_entera, prefijo_base = pedir_red_base()
        cantidad_subredes = pedir_cantidad_requerimientos()
        requerimientos = pedir_requerimientos(cantidad_subredes)

        #ordenar los requerimientos de mayor a menor cantidad de hosts y calcular el tamaño de bloque y hosts disponibles
        requerimientos_ordenados = ordenar_requerimientos(requerimientos)
        calcular_tamano_bloques(requerimientos_ordenados)

        #validar si los requerimientos caben en la red base
        cabe, necesarias, capacidad = validar_capacidad(requerimientos_ordenados, prefijo_base)
        if not cabe:
            print("\nERROR: Los requerimientos de direccionamiento superan la capacidad de la red base")
            print(f"       Se necesitan {necesarias} direcciones y la red solo tiene {capacidad}")
            if input("\n¿Desea ingresar los datos de nuevo? (s/n): ").strip().lower() == "s":
                print()
                continue
            return

        # Generar subredes VLSM y verificar solapamientos
        subredes = generar_subredes_vlsm(requerimientos_ordenados, red_base_entera, prefijo_base)
        if subredes is None or not verificar_solapamientos(subredes):
            print("\nERROR: No fue posible asignar las subredes sin invadir otros rangos")
            return

        #mostrar el orden de asignación, el resultado y el resumen del bloque
        mostrar_orden(requerimientos_ordenados)
        mostrar_resultado_vlsm(subredes)
        mostrar_resumen_vlsm(subredes, red_base_entera, prefijo_base)
        return
