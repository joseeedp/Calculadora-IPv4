#menu principal

#modulo flsm
from flsm import ejecutar_flsm
#modulo vlsm
from vlsm import ejecutar_vlsm

#funcion que muestra el menu principal
def mostrar_menu():
    print("CALCULADORA DE SUBREDES IPv4")
    print("1. FLSM (Máscara de longitud fija)")
    print("2. VLSM (Máscara de longitud variable)")
    print("3. Salir\n")

#funcion que ejecuta el menu y llama a las funciones de los modulos flsm y vlsm
def main():
    #bucle principal del menu
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            ejecutar_flsm()
            input("\ndigite Enter para volver al menú...")
        elif opcion == "2":
            ejecutar_vlsm()
            input("\ndigite Enter para volver al menú...")
        elif opcion == "3":
            print("\nGracias por preferirnos.")
            break
        #else en caso de que el usuario ingrese una opción no válida
        else:
            print("\nERROR: Opción no válida. Elija 1, 2 o 3.")

#funcion principal en la que se usa if 
if __name__ == "__main__":
    main()
