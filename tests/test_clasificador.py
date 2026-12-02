# tests/test_clasificador.py - Comprueba las cinco lecturas con el modelo y con la regla
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modelo_temperatura import predecir, estado_regla, leer_pruebas  # noqa: E402

# Casos leídos de datos/pruebas_entrada.csv
CASOS = leer_pruebas()


class TestClasificador(unittest.TestCase):
    def test_csv_de_pruebas(self):
        # El CSV debe traer las cinco lecturas del PASO 5 con su estado esperado
        self.assertEqual(CASOS, [(23.0, "NORMAL"), (24.9, "NORMAL"), (25.0, "ALERTA"),
                                 (25.1, "ALERTA"), (25.3, "ALERTA")])

    def test_regla(self):
        for temp, esperado in CASOS:
            with self.subTest(temp=temp):
                self.assertEqual(estado_regla(temp), esperado)

    def test_modelo(self):
        for temp, esperado in CASOS:
            with self.subTest(temp=temp):
                puntaje, estado = predecir(temp)
                self.assertEqual(estado, esperado)
                self.assertTrue(0.0 <= puntaje <= 1.0)

    def test_limite_25(self):
        # 25,0 °C debe ser ALERTA en los dos casos
        self.assertEqual(estado_regla(25.0), "ALERTA")
        self.assertGreaterEqual(predecir(25.0)[0], 0.5)


if __name__ == "__main__":
    unittest.main()
