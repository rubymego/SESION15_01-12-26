# sensor_simulado.py - Lecturas simuladas de temperatura por zona
# Modo normal: lee datos/lecturas_simuladas_almacen.csv y entrega una lectura por zona en orden
# (al terminar vuelve a empezar). Si falta el CSV, genera las lecturas al azar (caminata aleatoria
# entre 20 y 28 °C) y avisa en la terminal.
import os

import numpy as np
import pandas as pd

from configuracion import ZONAS, CSV_SIMULADAS

MINIMO, MAXIMO = 20.0, 28.0
CENTRO = 24.3   # valor al que tiende a volver la temperatura (modo aleatorio)
PASO = 0.3      # cuánto puede variar en cada lectura (modo aleatorio)


def leer_csv_simulado(ruta=CSV_SIMULADAS):
    """Devuelve {zona: [temperaturas en orden]} o None si el CSV no existe o no sirve."""
    if not os.path.exists(ruta):
        return None
    try:
        df = pd.read_csv(ruta, sep=";", encoding="utf-8-sig", dtype=str)
        # La temperatura puede venir con punto o con coma
        df["temp"] = pd.to_numeric(df["Temperatura (°C)"].str.replace(",", ".", regex=False), errors="coerce")
        df = df.dropna(subset=["temp"])
        lecturas = {z: df.loc[df["Zona"] == z, "temp"].round(1).tolist() for z in ZONAS}
        return lecturas if all(lecturas.values()) else None
    except Exception as error:
        print("No se pudo leer", ruta, "->", error)
        return None


class SensorSimulado:
    def __init__(self, semilla=None, usar_csv=True):
        # Con semilla el modo aleatorio se repite igual en cada ejecución
        self.azar = np.random.default_rng(semilla)
        self.actual = {"Recepción": 23.6, "Almacenamiento": 24.4, "Despacho": 23.0}
        for zona in ZONAS:
            self.actual.setdefault(zona, CENTRO)
        self.lecturas_csv = leer_csv_simulado() if usar_csv else None
        self.posicion = {zona: 0 for zona in ZONAS}
        if usar_csv:
            if self.lecturas_csv:
                total = sum(len(v) for v in self.lecturas_csv.values())
                print(f"Sensor simulado: {total} lecturas desde datos/lecturas_simuladas_almacen.csv")
            else:
                print("Aviso: no se encontró datos/lecturas_simuladas_almacen.csv; "
                      "se usan lecturas aleatorias (ejecuta generar_datos.py)")

    @property
    def origen(self):
        return "CSV" if self.lecturas_csv else "ALEATORIO"

    def leer(self, zona):
        """Devuelve la siguiente temperatura de la zona con un decimal."""
        if self.lecturas_csv:
            lista = self.lecturas_csv[zona]
            t = float(lista[self.posicion[zona] % len(lista)])   # al terminar vuelve al inicio
            self.posicion[zona] += 1
        else:
            t = self.actual[zona]
            t += 0.06 * (CENTRO - t) + self.azar.normal(0, PASO)  # vuelve un poco al centro + ruido
            t = round(float(np.clip(t, MINIMO, MAXIMO)), 1)
        self.actual[zona] = t
        return t

    def fijar(self, zona, temp):
        """En modo manual se cambia el valor y el sensor sigue desde ahí (modo aleatorio)."""
        self.actual[zona] = round(float(np.clip(temp, MINIMO, MAXIMO)), 1)
        return self.actual[zona]


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    sensor = SensorSimulado()
    for i in range(5):
        print([f"{z}: {sensor.leer(z)}" for z in ZONAS])
