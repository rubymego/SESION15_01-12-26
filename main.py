# main.py - Menú de consola del proyecto
import sys

import configuracion as cfg

sys.stdout.reconfigure(encoding="utf-8")


def menu():
    while True:
        print("\n=== MONITOR DE TEMPERATURA DEL ALMACÉN ===")
        print("1. Abrir panel completo")
        print("2. Pruebas de las cinco lecturas")
        print("3. Generar evidencias")
        print("4. Abrir tablero HTML")
        print("0. Salir")
        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            from monitor import ejecutar_panel
            ejecutar_panel()
        elif opcion == "2":
            from modelo_temperatura import cinco_pruebas, imprimir_pruebas
            imprimir_pruebas(cinco_pruebas())
        elif opcion == "3":
            import generar_evidencias
            generar_evidencias.main()
        elif opcion == "4":
            cfg.abrir_tablero()
        elif opcion == "0":
            print("Hasta luego.")
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    menu()
