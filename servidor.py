"""Interfaz web de la calculadora.

El cálculo sigue en flsm.py, vlsm.py y utilidades_ipv4.py.
Este archivo solo publica esa lógica en el navegador, en este equipo,
sin librerías externas y sin la librería ipaddress.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import webbrowser

from flsm import (
    CANTIDAD_MAXIMA_SUBREDES,
    CANTIDAD_MINIMA_SUBREDES,
    PREFIJO_POR_CLASE,
    armar_plan_flsm,
    describir_clase_local,
    interpretar_direccion_flsm,
)
from utilidades_ipv4 import (
    BITS_IPV4,
    entero_a_binario,
    entero_a_ip,
    formatear_red,
    mascara_entera_desde_prefijo,
    prefijo_a_mascara,
)
from vlsm import (
    completar_bloques,
    evaluar_capacidad,
    generar_subredes_vlsm,
    interpretar_red_base,
    interpretar_requerimientos,
    ordenar_requerimientos,
    rangos_sin_solaparse,
    resumir_bloque,
)

CARPETA_WEB = Path(__file__).resolve().parent / "web"
HOST = "127.0.0.1"
PUERTO_INICIAL = 8765

# Solo se entregan estos archivos. Así una ruta rara no puede leer el resto del disco.
ARCHIVOS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/estilos.css": ("estilos.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}


def responder_error(mensaje):
    """Respuesta JSON cuando el dato no sirve para calcular."""
    return {"ok": False, "mensaje": mensaje}


def serializar_flsm(plan):
    """Pasa el plan FLSM a textos que el navegador puede mostrar."""
    prefijo_original = plan["prefijo_original"]
    bits_prestados = plan["bits_prestados"]
    subredes = []
    for subred in plan["subredes"]:
        subredes.append({
            "numero": subred["numero"],
            "red": entero_a_ip(subred["red"]),
            "primera": entero_a_ip(subred["primera_ip"]),
            "ultima": entero_a_ip(subred["ultima_ip"]),
            "broadcast": entero_a_ip(subred["broadcast"]),
            "estado": subred["estado"],
        })

    return {
        "clase": plan["clase"],
        "detalle_clase": describir_clase_local(plan["clase"]),
        "prefijo_original": prefijo_original,
        "mascara_original": prefijo_a_mascara(prefijo_original),
        "binario_original": entero_a_binario(mascara_entera_desde_prefijo(prefijo_original)),
        "direccion_ingresada": entero_a_ip(plan["direccion_ip"]),
        "red_base": formatear_red(plan["red_base_entera"], prefijo_original),
        "ip_ajustada": plan["direccion_ip"] != plan["red_base_entera"],
        "subredes_solicitadas": plan["subredes_solicitadas"],
        "bits_prestados": bits_prestados,
        "potencia_anterior": 2 ** (bits_prestados - 1),
        "potencia": 2 ** bits_prestados,
        "cantidad_generada": plan["cantidad_generada"],
        "nuevo_prefijo": plan["nuevo_prefijo"],
        "mascara_nueva": plan["mascara_nueva"],
        "binario_nuevo": entero_a_binario(mascara_entera_desde_prefijo(plan["nuevo_prefijo"])),
        "bits_host": plan["bits_host"],
        "direcciones_por_subred": plan["direcciones_por_subred"],
        "hosts_utiles": plan["hosts_utiles"],
        "subredes": subredes,
    }


def calcular_flsm(datos):
    """Arma el plan FLSM a partir del JSON del formulario."""
    if not isinstance(datos, dict):
        return responder_error("La solicitud no tiene el formato esperado.")

    direccion = str(datos.get("direccion", ""))
    revision = interpretar_direccion_flsm(direccion)
    if not revision["ok"]:
        mensaje = revision["mensaje"] or (
            "Use cuatro números entre 0 y 255, separados por puntos."
        )
        return responder_error(mensaje)

    cantidad = datos.get("subredes")
    if isinstance(cantidad, bool) or not isinstance(cantidad, int):
        return responder_error(
            f"La cantidad de subredes debe ser un entero de "
            f"{CANTIDAD_MINIMA_SUBREDES} a {CANTIDAD_MAXIMA_SUBREDES}."
        )
    if cantidad < CANTIDAD_MINIMA_SUBREDES or cantidad > CANTIDAD_MAXIMA_SUBREDES:
        return responder_error(
            f"La cantidad de subredes debe estar entre "
            f"{CANTIDAD_MINIMA_SUBREDES} y {CANTIDAD_MAXIMA_SUBREDES}."
        )

    plan = armar_plan_flsm(revision["octetos"], cantidad)
    return {"ok": True, "plan": serializar_flsm(plan)}


def pasos_de_vlsm(requerimientos):
    """El mismo razonamiento que imprime la consola, en datos."""
    pasos = []
    for requerimiento in requerimientos:
        bits_host = requerimiento["bits_host"]
        pasos.append({
            "nombre": requerimiento["nombre"],
            "hosts": requerimiento["hosts"],
            "bits_host": bits_host,
            "hosts_anterior": 2 ** (bits_host - 1) - 2,
            "hosts_disponibles": requerimiento["hosts_disponibles"],
            "prefijo": requerimiento["prefijo"],
            "mascara": prefijo_a_mascara(requerimiento["prefijo"]),
            "direcciones": requerimiento["direcciones_totales"],
        })
    return pasos


def serializar_subredes_vlsm(subredes):
    """Convierte las direcciones enteras de cada bloque a texto."""
    filas = []
    for subred in subredes:
        filas.append({
            "nombre": subred["nombre"],
            "hosts_solicitados": subred["hosts_solicitados"],
            "hosts_disponibles": subred["hosts_disponibles"],
            "direcciones": subred["direcciones_totales"],
            "red": formatear_red(subred["red"], subred["prefijo"]),
            "mascara": prefijo_a_mascara(subred["prefijo"]),
            "prefijo": subred["prefijo"],
            "primera": entero_a_ip(subred["primera_ip"]),
            "ultima": entero_a_ip(subred["ultima_ip"]),
            "broadcast": entero_a_ip(subred["broadcast"]),
        })
    return filas


def serializar_resumen(resumen):
    """El resumen del bloque, con el rango libre ya en texto."""
    primera = resumen["primera_libre"]
    ultima = resumen["ultima_libre"]
    return {
        "total": resumen["total_bloque"],
        "asignadas": resumen["asignadas"],
        "reservadas": resumen["reservadas"],
        "hosts_disponibles": resumen["hosts_disponibles"],
        "hosts_solicitados": resumen["hosts_solicitados"],
        "sobrantes": resumen["sobrantes_internos"],
        "libres": resumen["libres"],
        "primera_libre": None if primera is None else entero_a_ip(primera),
        "ultima_libre": None if ultima is None else entero_a_ip(ultima),
    }


def calcular_vlsm(datos):
    """Arma el plan VLSM, o explica por qué los pedidos no caben."""
    if not isinstance(datos, dict):
        return responder_error("La solicitud no tiene el formato esperado.")

    revision = interpretar_red_base(str(datos.get("red", "")))
    if not revision["ok"]:
        mensaje = revision["mensaje"] or (
            "Use el formato IP/prefijo, por ejemplo 192.168.10.0/24."
        )
        return responder_error(mensaje)

    pedidos = interpretar_requerimientos(datos.get("subredes"))
    if not pedidos["ok"]:
        return responder_error(pedidos["mensaje"])

    ordenados = ordenar_requerimientos(pedidos["requerimientos"])
    completos = completar_bloques(ordenados)
    if completos is None:
        return responder_error(
            "Alguna subred pide más direcciones de las que existen en IPv4."
        )

    capacidad = evaluar_capacidad(completos, revision["prefijo"])
    respuesta = {
        "ok": capacidad["cabe"],
        "red_base": revision["red"],
        "clase": revision["clase"],
        "pasos": pasos_de_vlsm(completos),
        "capacidad": {
            "total": capacidad["capacidad_base"],
            "necesarias": capacidad["direcciones_necesarias"],
            "exponente": BITS_IPV4 - revision["prefijo"],
            "demasiado_grandes": [
                {
                    "nombre": item["nombre"],
                    "direcciones": item["direcciones_totales"],
                }
                for item in capacidad["demasiado_grandes"]
            ],
        },
    }

    if not capacidad["cabe"]:
        respuesta["mensaje"] = (
            f"Se necesitan {capacidad['direcciones_necesarias']} direcciones "
            f"y la red base solo tiene {capacidad['capacidad_base']}."
        )
        return respuesta

    subredes = generar_subredes_vlsm(
        completos, revision["red_entera"], revision["prefijo"]
    )
    if subredes is None or not rangos_sin_solaparse(subredes):
        return responder_error(
            "No fue posible asignar las subredes sin salir de la red o sin solapar rangos."
        )

    respuesta["mensaje"] = ""
    respuesta["subredes"] = serializar_subredes_vlsm(subredes)
    respuesta["resumen"] = serializar_resumen(
        resumir_bloque(subredes, revision["red_entera"], revision["prefijo"])
    )
    return respuesta


def vista_direccion(datos):
    """Clase de una IP mientras se escribe, para la ficha del formulario."""
    if not isinstance(datos, dict):
        return {"ok": False, "completo": False, "mensaje": ""}

    modo = datos.get("modo")
    if modo == "vlsm":
        revision = interpretar_red_base(str(datos.get("direccion", "")))
        if not revision["ok"]:
            return {
                "ok": False,
                "completo": revision.get("completo", False),
                "mensaje": revision.get("mensaje", ""),
            }
        return {
            "ok": True,
            "completo": True,
            "clase": revision["clase"],
            "detalle": f"Red {revision['red']}",
            "red": revision["red"],
        }

    revision = interpretar_direccion_flsm(str(datos.get("direccion", "")))
    if not revision["ok"]:
        return {
            "ok": False,
            "completo": revision.get("completo", False),
            "mensaje": revision.get("mensaje", ""),
        }

    prefijo = PREFIJO_POR_CLASE[revision["clase"]]
    return {
        "ok": True,
        "completo": True,
        "clase": revision["clase"],
        "detalle": revision["detalle"],
        "mascara": prefijo_a_mascara(prefijo),
        "prefijo": prefijo,
    }


class Manejador(BaseHTTPRequestHandler):
    """Atiende la página y las tres consultas: vista, FLSM y VLSM."""

    def do_GET(self):
        archivo = ARCHIVOS.get(self.path.split("?", 1)[0])
        if archivo is None:
            self.send_error(404)
            return

        nombre, tipo = archivo
        contenido = (CARPETA_WEB / nombre).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(contenido)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(contenido)

    def do_POST(self):
        ruta = self.path.split("?", 1)[0]
        acciones = {
            "/api/flsm": calcular_flsm,
            "/api/vlsm": calcular_vlsm,
            "/api/vista": vista_direccion,
        }
        accion = acciones.get(ruta)
        if accion is None:
            self.send_error(404)
            return

        try:
            longitud = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            self._json(responder_error("La solicitud no tiene un tamaño válido."), 400)
            return

        # Un plan de este ejercicio cabe holgadamente en 64 KB.
        if longitud < 0 or longitud > 65536:
            self._json(responder_error("La solicitud es demasiado grande."), 400)
            return

        try:
            crudo = self.rfile.read(longitud).decode("utf-8")
            datos = json.loads(crudo) if crudo else {}
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._json(responder_error("El formato de la solicitud no es válido."), 400)
            return

        self._json(accion(datos), 200)

    def _json(self, datos, codigo):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def log_message(self, formato, *args):
        # La ficha del formulario consulta /api/vista en cada tecla: no ensucia la consola.
        if self.path.split("?", 1)[0] == "/api/vista":
            return
        print(f"[web] {self.address_string()} {formato % args}")


def servir(abrir_navegador=True):
    """Publica la interfaz en este equipo y, si se pide, abre el navegador."""
    puerto = PUERTO_INICIAL
    servidor = None
    for intento in range(10):
        try:
            servidor = ThreadingHTTPServer((HOST, puerto), Manejador)
            break
        except OSError:
            puerto = PUERTO_INICIAL + intento + 1

    if servidor is None:
        print("No hay un puerto libre para abrir la interfaz.")
        return

    url = f"http://{HOST}:{puerto}/"
    print()
    print("Calculadora de subredes IPv4")
    print(f"Abierta en {url}")
    print("Deje esta ventana abierta mientras usa el navegador.")
    print("Ctrl+C la detiene. La consola sigue en: python main.py --consola")
    print()

    if abrir_navegador:
        # Un instante de espera para que el servidor ya esté escuchando.
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nInterfaz cerrada.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    servir()
