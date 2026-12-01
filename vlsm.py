"""Parte 2. VLSM (Variable Length Subnet Mask): máscara de longitud variable.

Cada subred recibe el bloque más pequeño que cubre los hosts pedidos.
Ese bloque siempre es una potencia de 2, porque tiene que alinearse
a una máscara. Se asigna primero la subred que más hosts pide: si una
subred grande quedara para el final, su dirección de red podría caer
en un número que no es múltiplo de su tamaño y el rango no sería válido.
"""

from utilidades_ipv4 import (
    ANCHO_LINEA,
    BITS_IPV4,
    HOSTS_MAXIMOS_EN_IPV4,
    calcular_bits_para_cantidad,
    calcular_broadcast,
    calcular_direccion_red,
    calcular_hosts_utilizables,
    convertir_a_entero,
    describir_rechazo,
    detectar_clase,
    entero_a_ip,
    formatear_red,
    imprimir_ficha,
    imprimir_subtitulo,
    imprimir_titulo,
    ip_a_entero,
    prefijo_a_mascara,
    preguntar_si_no,
    solicitar_entero,
    validar_ipv4,
)


# ---------------------------------------------------------------------------
# Entrada
# ---------------------------------------------------------------------------

def interpretar_red_base(texto):
    """Revisa una red CIDR sin preguntar nada. La usan la consola y la web.

    CIDR (Classless Inter-Domain Routing): el número tras la barra es
    el prefijo, o sea cuántos bits identifican a la red.
    Devuelve ok, la red como entero y el prefijo, o un mensaje de error.
    """
    texto = texto.strip()
    if "/" not in texto:
        return {"ok": False, "completo": False, "mensaje": ""}

    partes = texto.split("/")
    if len(partes) != 2 or partes[0] == "" or partes[1].strip() == "":
        return {
            "ok": False,
            "completo": True,
            "mensaje": "Use el formato IP/prefijo, por ejemplo 192.168.10.0/24.",
        }

    octetos = validar_ipv4(partes[0])
    if octetos is None:
        if partes[0].count(".") < 3:
            return {"ok": False, "completo": False, "mensaje": ""}
        return {
            "ok": False,
            "completo": True,
            "mensaje": "La dirección IPv4 no es válida. Use cuatro octetos de 0 a 255.",
        }

    prefijo_cidr = convertir_a_entero(partes[1])
    # /31 y /32 no sirven con la fórmula del curso (2^h - 2):
    # /31 deja 0 hosts útiles y /32 no llega ni a red y broadcast.
    if prefijo_cidr is None or prefijo_cidr > 30:
        return {
            "ok": False,
            "completo": True,
            "mensaje": (
                "El prefijo debe ser un entero entre 0 y 30. "
                "Con /31 o /32 la fórmula 2^h - 2 no deja hosts útiles."
            ),
        }

    primer_octeto = octetos[0]
    clase = detectar_clase(primer_octeto)
    if clase is None:
        return {
            "ok": False,
            "completo": True,
            "mensaje": "La red base debe ser una dirección de clase A, B o C. "
            + describir_rechazo(primer_octeto),
        }

    direccion_entera = ip_a_entero(octetos)
    red_real = calcular_direccion_red(direccion_entera, prefijo_cidr)
    if direccion_entera != red_real:
        return {
            "ok": False,
            "completo": True,
            "mensaje": (
                f"{entero_a_ip(direccion_entera)} no es la dirección de red de /{prefijo_cidr}. "
                f"La red correcta sería {formatear_red(red_real, prefijo_cidr)}."
            ),
        }

    return {
        "ok": True,
        "completo": True,
        "red_entera": direccion_entera,
        "prefijo": prefijo_cidr,
        "clase": clase,
        "red": formatear_red(direccion_entera, prefijo_cidr),
    }


def pedir_red_base():
    """Pide la red base en notación CIDR, por ejemplo 192.168.10.0/24.

    Comprueba el formato, que el prefijo deje hosts útiles, que la
    dirección sea de clase A, B o C, y que sea la dirección de red
    de ese prefijo (no una IP de host).
    Devuelve (red_base_entera, prefijo_cidr).
    """
    while True:
        texto = input("Red base con CIDR (ejemplo 192.168.10.0/24): ").strip()
        resultado = interpretar_red_base(texto)
        if not resultado["ok"]:
            mensaje = resultado["mensaje"] or (
                "Use el formato IP/prefijo, por ejemplo 192.168.10.0/24."
            )
            print("ERROR: " + mensaje)
            print()
            continue
        return resultado["red_entera"], resultado["prefijo"]


def pedir_requerimientos():
    """Pide cuántas subredes se van a crear y, de cada una, nombre y hosts.

    Cada requerimiento queda como un diccionario con "nombre" y "hosts".
    El nombre no puede repetirse: si se repite, el reporte se vuelve ambiguo.
    Los hosts tienen que ser un entero de 1 a 2^32 - 2.
    """
    cantidad_subredes = solicitar_entero(
        "Cantidad de subredes a crear (1 a 32): ",
        minimo=1,
        maximo=32,
    )

    requerimientos = []
    nombres_usados = []

    for numero in range(1, cantidad_subredes + 1):
        print(f"\nSubred {numero}:")

        while True:
            nombre = input("  Nombre (ejemplo Ventas): ").strip()
            if nombre == "":
                print("  ERROR: el nombre no puede estar vacío.")
                continue
            if nombre.casefold() in nombres_usados:
                print("  ERROR: ya existe una subred con ese nombre.")
                continue
            nombres_usados.append(nombre.casefold())
            break

        while True:
            cantidad_hosts = convertir_a_entero(input("  Hosts requeridos: "))
            if cantidad_hosts is None:
                print("  ERROR: ingrese un número entero, sin decimales, signos ni letras.")
                continue
            if cantidad_hosts < 1:
                print("  ERROR: los hosts deben ser un entero mayor que 0.")
                continue
            if cantidad_hosts > HOSTS_MAXIMOS_EN_IPV4:
                print("  ERROR: ninguna subred IPv4 puede pedir más de 2^32 - 2 hosts.")
                continue
            break

        requerimientos.append({
            "nombre": nombre,
            "hosts": cantidad_hosts,
        })

    return requerimientos


def interpretar_requerimientos(lista):
    """Revisa la lista de subredes que llega desde la interfaz web.

    Cada elemento trae nombre y hosts. El nombre no puede ir vacío ni
    repetirse. Los hosts son un entero de 1 a 2^32 - 2.
    """
    if not isinstance(lista, list) or len(lista) < 1:
        return {"ok": False, "mensaje": "Agregue al menos una subred."}
    if len(lista) > 32:
        return {"ok": False, "mensaje": "Un plan admite como máximo 32 subredes."}

    requerimientos = []
    nombres_usados = []
    for item in lista:
        if not isinstance(item, dict):
            return {"ok": False, "mensaje": "Hay una subred con datos incompletos."}

        nombre = str(item.get("nombre", "")).strip()
        if nombre == "":
            return {"ok": False, "mensaje": "Cada subred necesita un nombre."}
        if len(nombre) > 40:
            return {"ok": False, "mensaje": "Use nombres de hasta 40 caracteres."}
        if nombre.casefold() in nombres_usados:
            return {"ok": False, "mensaje": f"El nombre «{nombre}» está repetido."}

        cantidad_hosts = convertir_a_entero(str(item.get("hosts", "")).strip())
        if cantidad_hosts is None:
            return {
                "ok": False,
                "mensaje": f"Los hosts de {nombre} deben ser un entero, sin decimales ni letras.",
            }
        if cantidad_hosts < 1:
            return {"ok": False, "mensaje": f"Los hosts de {nombre} deben ser mayores que 0."}
        if cantidad_hosts > HOSTS_MAXIMOS_EN_IPV4:
            return {
                "ok": False,
                "mensaje": f"{nombre} pide más hosts de los que caben en IPv4 (2^32 - 2).",
            }

        nombres_usados.append(nombre.casefold())
        requerimientos.append({"nombre": nombre, "hosts": cantidad_hosts})

    return {"ok": True, "requerimientos": requerimientos}


# ---------------------------------------------------------------------------
# Cálculo
# ---------------------------------------------------------------------------

def obtener_hosts(requerimiento):
    """Clave para ordenar: los hosts que se pidieron, no los del bloque ya redondeado."""
    return requerimiento["hosts"]


def ordenar_requerimientos(requerimientos):
    """Ordena de mayor a menor cantidad de hosts.

    Se asignan primero los bloques grandes para que cada uno empiece
    en un múltiplo de su tamaño. Si dos subredes piden lo mismo, se
    conserva el orden en que se escribieron (el ordenamiento es estable).
    """
    return sorted(requerimientos, key=obtener_hosts, reverse=True)


def calcular_prefijo_optimo(hosts_solicitados):
    """Prefijo más ajustado que cumple 2^h - 2 >= hosts solicitados.

    Al sumar 2 se reservan la dirección de red y la de broadcast.
    h es el menor entero con 2^h >= hosts + 2.
    El prefijo es 32 - h: mientras más bits de host, más corto es el prefijo
    y más grande es el bloque.

    Devuelve None si h no cabe entre 2 y 32. Con hosts entre 1 y 2^32 - 2
    eso no ocurre; la comprobación evita un prefijo negativo si algún
    dato se saltara la validación.
    """
    direcciones_necesarias = hosts_solicitados + 2
    bits_host = calcular_bits_para_cantidad(direcciones_necesarias)

    if bits_host < 2 or bits_host > BITS_IPV4:
        return None

    return BITS_IPV4 - bits_host


def completar_bloques(requerimientos_ordenados):
    """Agrega a cada subred su prefijo, el tamaño del bloque y los hosts reales.

    El tamaño no es hosts + 2, sino la potencia de 2 que lo cubre.
    Ejemplo: 28 hosts necesitan 30 direcciones, y 30 se redondea a 32.
    Hay que reservar 32, no 30. Si se sumaran solo los hosts + 2,
    el plan podría parecer que cabe y después no entrar en la red.
    """
    completos = []

    for requerimiento in requerimientos_ordenados:
        prefijo = calcular_prefijo_optimo(requerimiento["hosts"])
        if prefijo is None:
            return None

        bits_host = BITS_IPV4 - prefijo
        completos.append({
            "nombre": requerimiento["nombre"],
            "hosts": requerimiento["hosts"],
            "prefijo": prefijo,
            "bits_host": bits_host,
            "direcciones_totales": 2 ** bits_host,
            "hosts_disponibles": calcular_hosts_utilizables(bits_host),
        })

    return completos


def evaluar_capacidad(requerimientos, prefijo_base):
    """Comprueba que la suma de los bloques quepa en la red base.

    Se suman las direcciones del bloque ya redondeado (red, hosts y
    broadcast). Devuelve un diccionario con el resultado y las subredes
    que, incluso solas, son más grandes que la red base.
    """
    capacidad_base = 2 ** (BITS_IPV4 - prefijo_base)
    direcciones_necesarias = 0
    demasiado_grandes = []

    for requerimiento in requerimientos:
        direcciones_necesarias = direcciones_necesarias + requerimiento["direcciones_totales"]
        if requerimiento["direcciones_totales"] > capacidad_base:
            demasiado_grandes.append(requerimiento)

    return {
        "cabe": direcciones_necesarias <= capacidad_base,
        "direcciones_necesarias": direcciones_necesarias,
        "capacidad_base": capacidad_base,
        "demasiado_grandes": demasiado_grandes,
    }


def generar_subredes_vlsm(requerimientos, red_base_entera, prefijo_base):
    """Asigna los bloques uno detrás de otro, sin huecos y sin solapes.

    El siguiente bloque empieza en broadcast_anterior + 1.
    Hay dos controles:
    1. El broadcast del bloque no puede pasar del broadcast de la red base.
    2. La dirección de red tiene que ser múltiplo del tamaño del bloque.
       Un /26 (64 direcciones) solo puede empezar en .0, .64, .128 o .192.
       Si no se cumple, devolver None: ese rango no es una subred válida.

    Con el orden de mayor a menor y una red base bien alineada, el
    segundo control no debería fallar. Se deja porque detecta un plan
    mal armado antes de imprimir direcciones que se pisan.
    """
    broadcast_base = calcular_broadcast(red_base_entera, prefijo_base)
    siguiente_direccion = red_base_entera
    subredes = []

    for requerimiento in requerimientos:
        tamano_bloque = requerimiento["direcciones_totales"]
        direccion_red = siguiente_direccion

        # Control de alineación: los bits de host de esta máscara deben estar en 0.
        if direccion_red % tamano_bloque != 0:
            return None

        direccion_broadcast = calcular_broadcast(direccion_red, requerimiento["prefijo"])

        # Control de cupo: el bloque tiene que terminar dentro de la red base.
        if direccion_broadcast > broadcast_base:
            return None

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

        # Sin huecos: la próxima red es la dirección que sigue al broadcast.
        siguiente_direccion = direccion_broadcast + 1

    return subredes


def rangos_sin_solaparse(subredes):
    """True si ningún par de bloques comparte direcciones.

    Dos rangos se pisan cuando cada uno empieza antes de que el otro
    termine. Se compara cada par (i, j) una sola vez.
    """
    for i in range(len(subredes)):
        for j in range(i + 1, len(subredes)):
            empieza_antes_del_fin = subredes[i]["red"] <= subredes[j]["broadcast"]
            el_otro_empieza_antes = subredes[j]["red"] <= subredes[i]["broadcast"]
            if empieza_antes_del_fin and el_otro_empieza_antes:
                return False
    return True


def resumir_bloque(subredes, red_base_entera, prefijo_base):
    """Totales del enunciado: direcciones del bloque, asignadas y libres.

    También separa, dentro de lo asignado, lo reservado (red y broadcast),
    lo que sí se puede usar y lo que sobra dentro del bloque. Ese sobrante
    no se puede prestar a otra subred: el bloque ya quedó cerrado.
    """
    total_bloque = 2 ** (BITS_IPV4 - prefijo_base)
    asignadas = 0
    hosts_disponibles = 0
    hosts_solicitados = 0

    for subred in subredes:
        asignadas = asignadas + subred["direcciones_totales"]
        hosts_disponibles = hosts_disponibles + subred["hosts_disponibles"]
        hosts_solicitados = hosts_solicitados + subred["hosts_solicitados"]

    # Dos direcciones reservadas por cada subred: red y broadcast.
    reservadas = 2 * len(subredes)
    libres = total_bloque - asignadas
    sobrantes_internos = hosts_disponibles - hosts_solicitados

    primera_libre = None
    ultima_libre = None
    if libres > 0 and len(subredes) > 0:
        # El espacio libre queda al final: no se abren huecos entre bloques.
        primera_libre = subredes[-1]["broadcast"] + 1
        ultima_libre = calcular_broadcast(red_base_entera, prefijo_base)

    return {
        "total_bloque": total_bloque,
        "asignadas": asignadas,
        "reservadas": reservadas,
        "hosts_disponibles": hosts_disponibles,
        "hosts_solicitados": hosts_solicitados,
        "sobrantes_internos": sobrantes_internos,
        "libres": libres,
        "primera_libre": primera_libre,
        "ultima_libre": ultima_libre,
    }


# ---------------------------------------------------------------------------
# Salida
# ---------------------------------------------------------------------------

def mostrar_calculo_vlsm(requerimientos, red_base_entera, prefijo_base, capacidad):
    """Muestra el orden, el prefijo de cada subred y si la suma cabe."""
    imprimir_subtitulo("CÁLCULO DEL PREFIJO ÓPTIMO (de mayor a menor)")

    for posicion, requerimiento in enumerate(requerimientos, start=1):
        bits_host = requerimiento["bits_host"]
        hosts = requerimiento["hosts"]
        # El tamaño anterior (la mitad) es el que se descartó por quedarse corto.
        hosts_del_bloque_anterior = 2 ** (bits_host - 1) - 2

        print(f"{posicion}. {requerimiento['nombre']}")
        print(f"   Hosts solicitados: {hosts}")
        print(f"   2^h - 2 >= {hosts}")
        print(f"   Con h = {bits_host - 1} hay {hosts_del_bloque_anterior} hosts útiles: no alcanza.")
        print(f"   Con h = {bits_host} hay {requerimiento['hosts_disponibles']} hosts útiles: sí alcanza.")
        print(f"   Prefijo: /{requerimiento['prefijo']}    "
              f"Máscara: {prefijo_a_mascara(requerimiento['prefijo'])}")
        print(f"   Bloque reservado: {requerimiento['direcciones_totales']} direcciones "
              f"(red + hosts + broadcast).")
        print()

    partes_suma = []
    total = 0
    for requerimiento in requerimientos:
        partes_suma.append(str(requerimiento["direcciones_totales"]))
        total = total + requerimiento["direcciones_totales"]

    print("Comprobación de capacidad:")
    print(f"  Red base: {formatear_red(red_base_entera, prefijo_base)}")
    print(f"  Capacidad: 2^({BITS_IPV4}-{prefijo_base}) = {capacidad} direcciones.")
    if len(partes_suma) == 1:
        print(f"  Suma de bloques: {total}.")
    else:
        print(f"  Suma de bloques: {' + '.join(partes_suma)} = {total}.")

    if total <= capacidad:
        print(f"  {total} <= {capacidad}: los requerimientos caben en la red base.")
    else:
        print(f"  ERROR: {total} > {capacidad}: no caben en la red base.")


def mostrar_reporte_vlsm(subredes):
    """Reporte por subred con los campos que pide el enunciado."""
    imprimir_subtitulo("REPORTE POR SUBRED")

    for numero, subred in enumerate(subredes, start=1):
        imprimir_ficha([
            ("Subred", f"{numero}. {subred['nombre']}"),
            ("Hosts solicitados", str(subred["hosts_solicitados"])),
            ("Hosts disponibles", str(subred["hosts_disponibles"])),
            ("Direcciones del bloque", str(subred["direcciones_totales"])),
            ("Red asignada", formatear_red(subred["red"], subred["prefijo"])),
            ("Máscara", f"{prefijo_a_mascara(subred['prefijo'])} (/{subred['prefijo']})"),
            ("Primera IP utilizable", entero_a_ip(subred["primera_ip"])),
            ("Última IP utilizable", entero_a_ip(subred["ultima_ip"])),
            ("Dirección de broadcast", entero_a_ip(subred["broadcast"])),
        ])


def mostrar_resumen_vlsm(resumen, red_base_entera, prefijo_base):
    """Totales del bloque: capacidad, lo asignado y lo que sigue libre."""
    imprimir_subtitulo("RESUMEN DEL BLOQUE")
    print(f"Red base: {formatear_red(red_base_entera, prefijo_base)}")
    print()
    campos = [
        ("Direcciones totales del bloque", resumen["total_bloque"]),
        ("Direcciones asignadas", resumen["asignadas"]),
        ("  Reservadas (red + broadcast)", resumen["reservadas"]),
        ("  Hosts disponibles", resumen["hosts_disponibles"]),
        ("  Hosts solicitados", resumen["hosts_solicitados"]),
        ("  Sobrantes dentro de los bloques", resumen["sobrantes_internos"]),
        ("Direcciones libres restantes", resumen["libres"]),
    ]
    ancho = 0
    for etiqueta, _valor in campos:
        if len(etiqueta) > ancho:
            ancho = len(etiqueta)
    for etiqueta, valor in campos:
        print(f"{etiqueta.ljust(ancho)} : {valor}")

    if resumen["libres"] > 0:
        rango_libre = (f"{entero_a_ip(resumen['primera_libre'])} a "
                       f"{entero_a_ip(resumen['ultima_libre'])}")
        print(f"{'Rango todavía sin asignar'.ljust(ancho)} : {rango_libre}")
    else:
        print("No quedan direcciones libres en la red base.")

    if resumen["sobrantes_internos"] > 0:
        print("El sobrante interno no se puede ceder: ese bloque ya tiene máscara fija.")


def ofrecer_reintento():
    """Pregunta si se vuelven a cargar los datos. False vuelve al menú."""
    return preguntar_si_no("\n¿Desea ingresar los datos de nuevo? (s/n): ")


def ejecutar_vlsm():
    """Pide la red y los requerimientos, asigna los bloques y muestra el reporte.

    Si la suma no cabe, o si una asignación quedara desalineada, no imprime
    un plan inválido: explica el motivo y ofrece cargar los datos otra vez.
    """
    imprimir_titulo("PARTE 2. VLSM (máscara de longitud variable)")
    print("Cada subred recibe el bloque más pequeño que cubre sus hosts.")
    print("Los pedidos se ordenan de mayor a menor antes de asignar.")
    print("La suma de los bloques (ya redondeados a potencia de 2)")
    print("no puede superar la capacidad de la red base.")
    print("-" * ANCHO_LINEA)

    while True:
        red_base_entera, prefijo_base = pedir_red_base()
        requerimientos = pedir_requerimientos()
        requerimientos_ordenados = ordenar_requerimientos(requerimientos)
        requerimientos_completos = completar_bloques(requerimientos_ordenados)

        if requerimientos_completos is None:
            print()
            print("ERROR: alguna subred pide más direcciones de las que existen en IPv4.")
            if ofrecer_reintento():
                print()
                continue
            return

        capacidad = evaluar_capacidad(requerimientos_completos, prefijo_base)
        mostrar_calculo_vlsm(
            requerimientos_completos,
            red_base_entera,
            prefijo_base,
            capacidad["capacidad_base"],
        )

        if not capacidad["cabe"]:
            print()
            for requerimiento in capacidad["demasiado_grandes"]:
                print(f"ERROR: {requerimiento['nombre']} sola necesita "
                      f"{requerimiento['direcciones_totales']} direcciones y la red base "
                      f"solo tiene {capacidad['capacidad_base']}.")
            print("No se asignó ninguna dirección, para no publicar un plan que no cabe.")
            if ofrecer_reintento():
                print()
                continue
            return

        subredes = generar_subredes_vlsm(
            requerimientos_completos, red_base_entera, prefijo_base
        )
        if subredes is None or not rangos_sin_solaparse(subredes):
            print()
            print("ERROR: no fue posible asignar las subredes sin salir de la red")
            print("       o sin solapar rangos. Revise los hosts pedidos.")
            if ofrecer_reintento():
                print()
                continue
            return

        mostrar_reporte_vlsm(subredes)
        resumen = resumir_bloque(subredes, red_base_entera, prefijo_base)
        mostrar_resumen_vlsm(resumen, red_base_entera, prefijo_base)
        return


if __name__ == "__main__":
    print("Para usar el menú, ejecute: python main.py")
