"""Parte 1. FLSM (Fixed Length Subnet Mask): máscara de longitud fija.

Todas las subredes quedan del mismo tamaño. A la máscara de la clase
se le prestan n bits de la parte de host. n es el menor entero que
cumple 2^n >= cantidad de subredes pedidas.
"""

from utilidades_ipv4 import (
    ANCHO_LINEA,
    BITS_IPV4,
    calcular_bits_para_cantidad,
    calcular_broadcast,
    calcular_direccion_red,
    calcular_hosts_utilizables,
    describir_rechazo,
    detectar_clase,
    entero_a_binario,
    entero_a_ip,
    imprimir_subtitulo,
    imprimir_tabla,
    imprimir_titulo,
    ip_a_entero,
    mascara_entera_desde_prefijo,
    prefijo_a_mascara,
    solicitar_entero,
    validar_ipv4,
)


# Máscara por defecto de cada clase (esquema classful, con clases).
# Clase A usa los primeros 8 bits, B los primeros 16 y C los primeros 24.
PREFIJO_POR_CLASE = {"A": 8, "B": 16, "C": 24}

# El enunciado pide un entero entre 4 y 8, inclusive.
CANTIDAD_MINIMA_SUBREDES = 4
CANTIDAD_MAXIMA_SUBREDES = 8


def describir_clase_local(clase):
    """Texto corto para mostrar por qué se eligió la máscara de la clase."""
    if clase == "A":
        return "primer octeto de 1 a 126, máscara por defecto /8"
    if clase == "B":
        return "primer octeto de 128 a 191, máscara por defecto /16"
    return "primer octeto de 192 a 223, máscara por defecto /24"


# ---------------------------------------------------------------------------
# Entrada
# ---------------------------------------------------------------------------

def interpretar_direccion_flsm(texto):
    """Revisa una IPv4 sin preguntar nada. La usan la consola y la interfaz web.

    Devuelve ok y los octetos si es clase A, B o C.
    completo en False significa que el texto todavía no parece una IP terminada,
    para no marcar error mientras la persona sigue escribiendo.
    """
    texto = texto.strip()
    if texto == "" or texto.count(".") < 3:
        return {"ok": False, "completo": False, "mensaje": ""}

    octetos = validar_ipv4(texto)
    if octetos is None:
        return {
            "ok": False,
            "completo": True,
            "mensaje": "Use cuatro números entre 0 y 255, separados por puntos.",
        }

    # El primer octeto decide la clase y, con ella, la máscara inicial.
    clase = detectar_clase(octetos[0])
    if clase is None:
        return {
            "ok": False,
            "completo": True,
            "mensaje": describir_rechazo(octetos[0]) + " Solo se aceptan clases A, B y C.",
        }

    return {
        "ok": True,
        "completo": True,
        "octetos": octetos,
        "clase": clase,
        "detalle": describir_clase_local(clase),
    }


def pedir_direccion_flsm():
    """Pide una IPv4 hasta que sea válida y de clase A, B o C.

    Si el formato está mal, o si es clase D, clase E, 0.x.x.x o 127.x.x.x,
    explica el error y vuelve a preguntar. Devuelve los cuatro octetos.
    """
    while True:
        texto_ip = input("Dirección IPv4 (ejemplo 192.168.10.0): ")
        resultado = interpretar_direccion_flsm(texto_ip)
        if not resultado["ok"]:
            mensaje = resultado["mensaje"] or (
                "Use cuatro números entre 0 y 255, separados por puntos."
            )
            print("ERROR: " + mensaje)
            print("       Ejemplo válido: 192.168.10.0")
            print()
            continue
        return resultado["octetos"]


def pedir_cantidad_subredes_flsm():
    """Pide la cantidad de subredes. Tiene que ser un entero de 4 a 8."""
    return solicitar_entero(
        "Cantidad de subredes (entero de 4 a 8): ",
        CANTIDAD_MINIMA_SUBREDES,
        CANTIDAD_MAXIMA_SUBREDES,
    )


# ---------------------------------------------------------------------------
# Cálculo
# ---------------------------------------------------------------------------

def generar_subredes_flsm(red_base_entera, nuevo_prefijo, subredes_solicitadas, cantidad_generada):
    """Arma la lista de subredes, todas del mismo tamaño.

    La subred número k (contando desde 0) empieza en:
        red_base + k * direcciones_por_subred
    Dentro de cada bloque:
        dirección de red          = inicio
        primera IP utilizable     = inicio + 1
        dirección de broadcast    = inicio + tamaño - 1
        última IP utilizable      = broadcast - 1

    FLSM solo puede crear una potencia de 2. Si se piden 5, 6 o 7,
    se generan 8. Las que pasan de lo pedido quedan marcadas como
    disponibles: existen, pero no se usaron para el pedido.
    """
    bits_host = BITS_IPV4 - nuevo_prefijo
    direcciones_por_subred = 2 ** bits_host
    subredes = []

    for indice in range(cantidad_generada):
        direccion_red = red_base_entera + indice * direcciones_por_subred
        direccion_broadcast = calcular_broadcast(direccion_red, nuevo_prefijo)

        if indice < subredes_solicitadas:
            estado = "Asignada"
        else:
            estado = "Disponible"

        subredes.append({
            "numero": indice + 1,
            "red": direccion_red,
            "primera_ip": direccion_red + 1,
            "ultima_ip": direccion_broadcast - 1,
            "broadcast": direccion_broadcast,
            "estado": estado,
        })

    return subredes


def armar_plan_flsm(octetos, subredes_solicitadas):
    """Calcula máscara, hosts y la lista de subredes. No imprime nada.

    Separar el cálculo de la impresión permite comprobar los números
    sin depender de lo que se escribe en pantalla.
    """
    clase = detectar_clase(octetos[0])
    prefijo_original = PREFIJO_POR_CLASE[clase]

    # Si el usuario escribió una IP de host, se baja a la red de su clase.
    # Ejemplo: 172.16.5.10 es clase B, así que la red base es 172.16.0.0/16.
    direccion_ip = ip_a_entero(octetos)
    red_base_entera = calcular_direccion_red(direccion_ip, prefijo_original)

    # n = bits prestados. Se busca el menor n con 2^n >= subredes pedidas.
    bits_prestados = calcular_bits_para_cantidad(subredes_solicitadas)
    nuevo_prefijo = prefijo_original + bits_prestados

    # h = bits que siguen siendo de host después del préstamo.
    # Con el tope de 8 subredes se prestan como máximo 3 bits.
    # La clase C pasa de /24 a /27 y conserva 5 bits de host,
    # así que 2^h - 2 no llega a cero dentro de este ejercicio.
    bits_host = BITS_IPV4 - nuevo_prefijo
    direcciones_por_subred = 2 ** bits_host
    hosts_utiles = calcular_hosts_utilizables(bits_host)
    mascara_nueva = prefijo_a_mascara(nuevo_prefijo)

    # 2^n puede ser mayor que lo pedido (5, 6 y 7 se redondean a 8).
    cantidad_generada = 2 ** bits_prestados
    subredes = generar_subredes_flsm(
        red_base_entera, nuevo_prefijo, subredes_solicitadas, cantidad_generada
    )

    return {
        "clase": clase,
        "prefijo_original": prefijo_original,
        "direccion_ip": direccion_ip,
        "red_base_entera": red_base_entera,
        "subredes_solicitadas": subredes_solicitadas,
        "bits_prestados": bits_prestados,
        "cantidad_generada": cantidad_generada,
        "nuevo_prefijo": nuevo_prefijo,
        "mascara_nueva": mascara_nueva,
        "bits_host": bits_host,
        "direcciones_por_subred": direcciones_por_subred,
        "hosts_utiles": hosts_utiles,
        "subredes": subredes,
    }


# ---------------------------------------------------------------------------
# Salida
# ---------------------------------------------------------------------------

def mostrar_plan_flsm(plan):
    """Muestra la clase, el préstamo de bits, la máscara y los hosts útiles."""
    clase = plan["clase"]
    prefijo_original = plan["prefijo_original"]
    bits_prestados = plan["bits_prestados"]
    bits_host = plan["bits_host"]
    subredes_solicitadas = plan["subredes_solicitadas"]
    potencia = 2 ** bits_prestados
    potencia_anterior = 2 ** (bits_prestados - 1)

    imprimir_subtitulo("DATOS DE PARTIDA")
    print(f"Clase detectada:     Clase {clase} ({describir_clase_local(clase)})")
    print(f"Máscara por defecto: {prefijo_a_mascara(prefijo_original)} (/{prefijo_original})")

    if plan["direccion_ip"] != plan["red_base_entera"]:
        print()
        print("Aviso: la IP ingresada no es la dirección de red de su clase.")
        print(f"       IP ingresada: {entero_a_ip(plan['direccion_ip'])}")
        print(f"       Red base:     {entero_a_ip(plan['red_base_entera'])}/{prefijo_original}")
        print("       Se apagaron los bits de host de la máscara de clase.")
    else:
        print(f"Red base:            {entero_a_ip(plan['red_base_entera'])}/{prefijo_original}")

    imprimir_subtitulo("CÁLCULO DE LA NUEVA MÁSCARA")
    print(f"1. Bits prestados: el menor n tal que 2^n >= {subredes_solicitadas}.")
    print(f"   2^{bits_prestados - 1} = {potencia_anterior} no alcanza.")
    print(f"   2^{bits_prestados} = {potencia} sí alcanza. Se prestan {bits_prestados} bits.")
    print(f"2. Nuevo prefijo: /{prefijo_original} + {bits_prestados} = /{plan['nuevo_prefijo']}.")
    print(f"3. Máscara nueva: {plan['mascara_nueva']} (/{plan['nuevo_prefijo']}).")
    print(f"4. Bits de host: h = {BITS_IPV4} - {plan['nuevo_prefijo']} = {bits_host}.")
    print(f"5. Hosts útiles por subred: 2^{bits_host} - 2 = {plan['hosts_utiles']}.")
    print(f"6. Salto entre subredes: 2^{bits_host} = {plan['direcciones_por_subred']} direcciones.")

    # La máscara en binario muestra qué bits pasaron de host a red.
    binario_clase = entero_a_binario(mascara_entera_desde_prefijo(prefijo_original))
    binario_nuevo = entero_a_binario(mascara_entera_desde_prefijo(plan["nuevo_prefijo"]))
    print()
    print("Máscara en binario. Los bits que pasan de 0 a 1 son los prestados:")
    # El prefijo ocupa 2 columnas para que /8 y /16 alineen con /11 y /27.
    print(f"  clase /{prefijo_original:>2}: {binario_clase}")
    print(f"  nueva /{plan['nuevo_prefijo']:>2}: {binario_nuevo}")

    if plan["cantidad_generada"] != subredes_solicitadas:
        print()
        print(f"Se pidieron {subredes_solicitadas} subredes, pero FLSM solo crea potencias de 2.")
        print(f"Se generan {plan['cantidad_generada']} subredes iguales. "
              f"Las últimas {plan['cantidad_generada'] - subredes_solicitadas} "
              "quedan disponibles.")


def mostrar_tabla_flsm(plan):
    """Tabla que pide el enunciado: número, red, primera, última y broadcast.

    La columna Estado distingue lo pedido (Asignada) de lo que sobra
    por redondear a la potencia de 2 (Disponible).
    """
    imprimir_subtitulo("TABLA DE SUBREDES")
    filas = []
    for subred in plan["subredes"]:
        filas.append([
            subred["numero"],
            entero_a_ip(subred["red"]),
            entero_a_ip(subred["primera_ip"]),
            entero_a_ip(subred["ultima_ip"]),
            entero_a_ip(subred["broadcast"]),
            subred["estado"],
        ])

    imprimir_tabla(
        [
            "Número",
            "Dirección de red",
            "Primera IP utilizable",
            "Última IP utilizable",
            "Dirección de broadcast",
            "Estado",
        ],
        filas,
    )
    print(f"Hosts útiles en cada subred asignada: {plan['hosts_utiles']}")


def ejecutar_flsm():
    """Pide los datos, calcula el plan FLSM y lo muestra."""
    imprimir_titulo("PARTE 1. FLSM (máscara de longitud fija)")
    print("Todas las subredes salen del mismo tamaño.")
    print("La cantidad pedida se redondea a la potencia de 2 siguiente.")
    print("Clases admitidas: A (1-126), B (128-191) y C (192-223).")
    print("-" * ANCHO_LINEA)

    octetos = pedir_direccion_flsm()
    subredes_solicitadas = pedir_cantidad_subredes_flsm()
    plan = armar_plan_flsm(octetos, subredes_solicitadas)
    mostrar_plan_flsm(plan)
    mostrar_tabla_flsm(plan)


if __name__ == "__main__":
    print("Para usar el menú, ejecute: python main.py")
