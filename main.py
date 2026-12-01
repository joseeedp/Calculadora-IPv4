"""Calculadora de subredes IPv4.

FLSM (Fixed Length Subnet Mask): máscara de subred de longitud fija.
VLSM (Variable Length Subnet Mask): máscara de subred de longitud variable.

Por defecto abre la interfaz en el navegador. El cálculo sigue en
flsm.py, vlsm.py y utilidades_ipv4.py. La consola queda en --consola.
"""

import sys

from flsm import ejecutar_flsm
from vlsm import ejecutar_vlsm

from utilidades_ipv4 import ANCHO_LINEA


def mostrar_menu():
    """Muestra las tres opciones: FLSM, VLSM o salir."""
    print()
    print("=" * ANCHO_LINEA)
    print("CALCULADORA DE SUBREDES IPv4")
    print("Redes I")
    print("=" * ANCHO_LINEA)
    # FLSM: todas las subredes con la misma máscara.
    # VLSM: cada subred con la máscara más ajustada a los hosts que pide.
    print("1. FLSM  - máscara de longitud fija (todas las subredes iguales)")
    print("2. VLSM  - máscara de longitud variable (cada subred, el tamaño justo)")
    print("3. Salir")
    print("=" * ANCHO_LINEA)


def pausar():
    """Espera Enter para que el resultado no desaparezca al volver al menú."""
    input("\nPresione Enter para volver al menú...")


def menu_consola():
    """Repite el menú de texto hasta que se elige salir."""
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción (1, 2 o 3): ").strip()

        if opcion == "1":
            ejecutar_flsm()
            pausar()
        elif opcion == "2":
            ejecutar_vlsm()
            pausar()
        elif opcion == "3":
            print("\nHasta luego.")
            break
        else:
            print("\nERROR: opción no válida. Digite 1, 2 o 3.")


def main():
    """Abre la interfaz web, o la consola si se pidió --consola."""
    if "--consola" in sys.argv:
        try:
            menu_consola()
        except KeyboardInterrupt:
            print("\n\nEjecución interrumpida. Hasta luego.")
        except EOFError:
            print("\n\nFin de la entrada. Hasta luego.")
        return

    from servidor import servir
    servir()


if __name__ == "__main__":
    main()
