# sensor_simulado.py - Lecturas simuladas de temperatura por zona
# Cada zona cambia poco a poco (caminata aleatoria) entre 20 y 28 °C,
# así de vez en cuando pasa de 25,0 °C y aparecen alertas.
import numpy as np

from configuracion import ZONAS

MINIMO, MAXIMO = 20.0, 28.0
CENTRO = 24.3   # valor al que tiende a volver la temperatura
PASO = 0.3      # cuánto puede variar en cada lectura


class SensorSimulado:
    def __init__(self, semilla=None):
        # Con semilla las lecturas se repiten igual en cada ejecución
        self.azar = np.random.default_rng(semilla)
        self.actual = {"Recepción": 23.6, "Almacenamiento": 24.4, "Despacho": 23.0}
        for zona in ZONAS:
            self.actual.setdefault(zona, CENTRO)

    def leer(self, zona):
        """Devuelve la siguiente temperatura de la zona con un decimal."""
        t = self.actual[zona]
        t += 0.06 * (CENTRO - t) + self.azar.normal(0, PASO)  # vuelve un poco al centro + ruido
        t = round(float(np.clip(t, MINIMO, MAXIMO)), 1)
        self.actual[zona] = t
        return t

    def fijar(self, zona, temp):
        """En modo manual se cambia el valor y el sensor sigue desde ahí."""
        self.actual[zona] = round(float(np.clip(temp, MINIMO, MAXIMO)), 1)
        return self.actual[zona]


if __name__ == "__main__":
    sensor = SensorSimulado(semilla=1)
    for i in range(5):
        print([f"{z}: {sensor.leer(z)}" for z in ZONAS])
