# modelo_temperatura.py - Carga modelo.tflite y clasifica la temperatura
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"   # ocultar avisos de TensorFlow
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import tensorflow as tf

from configuracion import MODELO_TFLITE, UMBRAL, UMBRAL_PUNTAJE, CSV_PRUEBAS_ENTRADA

_interprete = None


def cargar_modelo():
    """Carga el intérprete de TensorFlow Lite una sola vez."""
    global _interprete
    if _interprete is None:
        if not os.path.exists(MODELO_TFLITE):
            raise FileNotFoundError("No existe modelo.tflite. Ejecuta primero: python entrenar.py")
        with warnings.catch_warnings():  # ocultar el aviso de "deprecated" del intérprete
            warnings.simplefilter("ignore")
            _interprete = tf.lite.Interpreter(model_path=MODELO_TFLITE)
        _interprete.allocate_tensors()
    return _interprete


def estado_regla(temp):
    # Regla del almacén: desde 25,0 °C es ALERTA
    return "ALERTA" if temp >= UMBRAL else "NORMAL"


def estado_modelo(puntaje):
    # Regla del modelo: puntaje >= 0,5 es ALERTA
    return "ALERTA" if puntaje >= UMBRAL_PUNTAJE else "NORMAL"


def predecir(temp):
    """Pasa la temperatura por el modelo. Devuelve (puntaje, estado)."""
    modelo = cargar_modelo()
    entrada = modelo.get_input_details()[0]
    salida = modelo.get_output_details()[0]
    modelo.set_tensor(entrada["index"], np.array([[temp]], dtype=np.float32))
    modelo.invoke()
    puntaje = float(modelo.get_tensor(salida["index"])[0][0])
    return puntaje, estado_modelo(puntaje)


def leer_pruebas():
    """Lee datos/pruebas_entrada.csv (temperatura;estado_esperado)."""
    if not os.path.exists(CSV_PRUEBAS_ENTRADA):
        raise FileNotFoundError("Falta datos/pruebas_entrada.csv. Ejecuta primero: python generar_datos.py")
    df = pd.read_csv(CSV_PRUEBAS_ENTRADA, sep=";", encoding="utf-8-sig")
    return [(float(t), str(e).strip().upper()) for t, e in zip(df["temperatura"], df["estado_esperado"])]


def cinco_pruebas():
    """Ejecuta las lecturas de pruebas_entrada.csv y devuelve una lista de filas."""
    filas = []
    for temp, esperado in leer_pruebas():
        puntaje, mostrado = predecir(temp)
        filas.append({
            "Temperatura": temp,
            "Estado esperado (regla >= 25,0)": esperado,
            "Puntaje real": float(f"{puntaje:.6g}"),  # 6 cifras, sin redondear a 0 o 1
            "Estado mostrado": mostrado,
            "Coincide": "Sí" if esperado == mostrado else "No",
        })
    return filas


def texto_puntaje(p):
    """Puntaje legible: 6 decimales, o notación científica si es muy pequeño."""
    return f"{p:.6f}" if p >= 0.001 else f"{p:.3e}"


def imprimir_pruebas(filas):
    """Muestra la tabla de las cinco pruebas en la terminal."""
    print(f"{'Temperatura':>11} | {'Esperado':8} | {'Puntaje real':>12} | {'Mostrado':8} | Coincide")
    print("-" * 62)
    for f in filas:
        print(f"{f['Temperatura']:>9.1f} °C | {f['Estado esperado (regla >= 25,0)']:8} | "
              f"{texto_puntaje(f['Puntaje real']):>12} | {f['Estado mostrado']:8} | {f['Coincide']}")
    coinciden = sum(f["Coincide"] == "Sí" for f in filas)
    print(f"Coincidieron {coinciden} de {len(filas)}")
    return coinciden
