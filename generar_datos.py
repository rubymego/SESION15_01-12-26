# generar_datos.py - Crea los CSV de entrada del proyecto en datos/
#   entrenamiento_temperaturas.csv  -> lo lee entrenar.py
#   pruebas_entrada.csv             -> lo leen pruebas.py, la tecla T, los tests y generar_evidencias.py
#   lecturas_simuladas_almacen.csv  -> lo lee sensor_simulado.py (si ya existe, no se cambia)
import os
import sys
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

import configuracion as cfg

sys.stdout.reconfigure(encoding="utf-8")

SEMILLA = 42
CANTIDAD = 2000


def datos_entrenamiento():
    """Los mismos 2000 datos que generaba entrenar.py (semilla 42, 10 a 40 °C, un decimal)."""
    np.random.seed(SEMILLA)
    temps = np.round(np.random.uniform(10, 40, CANTIDAD), 1)
    temps[:5] = [23.0, 24.9, 25.0, 25.1, 25.3]   # las cinco lecturas de prueba
    etiquetas = (temps >= cfg.UMBRAL).astype(int)  # 1 = ALERTA desde 25,0 °C
    return pd.DataFrame({
        "temperatura": temps,
        "etiqueta": etiquetas,
        "estado": np.where(etiquetas == 1, "ALERTA", "NORMAL"),
    })


def datos_pruebas():
    temps = [23.0, 24.9, 25.0, 25.1, 25.3]
    return pd.DataFrame({"temperatura": temps,
                         "estado_esperado": ["ALERTA" if t >= cfg.UMBRAL else "NORMAL" for t in temps]})


def lecturas_simuladas():
    """120 lecturas (40 por zona) entre 20 y 28 °C, algunas desde 25,0 °C."""
    azar = np.random.default_rng(15)
    actual = {"Recepción": 23.6, "Almacenamiento": 24.4, "Despacho": 23.0}
    inicio = datetime(2026, 12, 1, 8, 0, 0)
    filas = []
    for i in range(40):
        for j, zona in enumerate(cfg.ZONAS):
            t = actual[zona] + 0.06 * (24.3 - actual[zona]) + azar.normal(0, 0.35)
            t = round(float(np.clip(t, 20, 28)), 1)
            actual[zona] = t
            fecha = inicio + timedelta(minutes=5 * i, seconds=j)
            filas.append([fecha.strftime("%d/%m/%Y %H:%M:%S"), zona, t,
                          "ALERTA" if t >= cfg.UMBRAL else "NORMAL", "—", "—"])
    return pd.DataFrame(filas, columns=["Fecha y hora", "Zona", "Temperatura (°C)", "Estado", "Modelo", "Regla vs modelo"])


def guardar(df, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    df.to_csv(ruta, sep=";", index=False, encoding="utf-8-sig")
    print(f"  {os.path.relpath(ruta, cfg.BASE)}: {len(df)} filas")


def main():
    print("Creando CSV de entrada en datos/")
    guardar(datos_entrenamiento(), cfg.CSV_ENTRENAMIENTO)
    guardar(datos_pruebas(), cfg.CSV_PRUEBAS_ENTRADA)
    if os.path.exists(cfg.CSV_SIMULADAS):
        print("  datos/lecturas_simuladas_almacen.csv: ya existe, se usa el actual")
    else:
        guardar(lecturas_simuladas(), cfg.CSV_SIMULADAS)


if __name__ == "__main__":
    main()
