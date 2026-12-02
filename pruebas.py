# pruebas.py - Las cinco lecturas del PASO 5 con el modelo TensorFlow Lite
# Usa la misma predicción que el monitor (modelo_temperatura.py), sin ajustar nada
import sys

import pandas as pd

import configuracion as cfg
from modelo_temperatura import cinco_pruebas, imprimir_pruebas
from registro import exportar_csv

sys.stdout.reconfigure(encoding="utf-8")  # para que se vean las tildes


def main():
    print("Pruebas leídas de datos/pruebas_entrada.csv")
    filas = cinco_pruebas()
    imprimir_pruebas(filas)
    diferentes = [f for f in filas if f["Coincide"] == "No"]
    if diferentes:
        print("Diferencias:")
        for f in diferentes:
            print(f"  {f['Temperatura']} °C: esperado {f['Estado esperado (regla >= 25,0)']}, "
                  f"modelo {f['Estado mostrado']} (puntaje {f['Puntaje real']})")
    exportar_csv(pd.DataFrame(filas), cfg.CSV_PRUEBAS)
    print("Tabla guardada en evidencias/pruebas_resultados.csv")


if __name__ == "__main__":
    main()
