# entrenar.py - Entrena el clasificador NORMAL / ALERTA y lo guarda como modelo.tflite
# SENATI - Seminario de Complementación Práctica II - Monitor de temperatura de almacén
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"  # ocultar avisos largos de TensorFlow
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"  # ocultar aviso de oneDNN
import io
import sys
import contextlib
sys.stdout.reconfigure(encoding="utf-8")  # para que se vean las tildes
os.chdir(os.path.dirname(os.path.abspath(__file__)))  # guardar los modelos en la carpeta del proyecto

import numpy as np
import pandas as pd
import tensorflow as tf

UMBRAL = 25.0      # desde 25,0 °C es ALERTA
SEMILLA = 42
CSV_DATOS = os.path.join("datos", "entrenamiento_temperaturas.csv")

# Semilla fija para que el resultado sea repetible
np.random.seed(SEMILLA)
tf.random.set_seed(SEMILLA)
tf.keras.utils.set_random_seed(SEMILLA)

# 1) Leer los datos de datos/entrenamiento_temperaturas.csv (los crea generar_datos.py)
if not os.path.exists(CSV_DATOS):
    print(f"No existe {CSV_DATOS}. Ejecuta primero: python generar_datos.py")
    sys.exit(1)
datos = pd.read_csv(CSV_DATOS, sep=";", encoding="utf-8-sig")
CANTIDAD = len(datos)
print(f"Datos leídos de {CSV_DATOS}: {CANTIDAD} filas")
temps = datos["temperatura"].to_numpy(dtype=float)

# 2) Etiquetas del CSV: 0 = NORMAL (< 25,0) y 1 = ALERTA (>= 25,0)
etiquetas = datos["etiqueta"].to_numpy(dtype="float32")

# 3) Mezclar y separar 80 % entrenamiento y 20 % evaluación.
# El generador se avanza igual que cuando los datos se creaban aquí (2000 valores),
# así la mezcla y el modelo salen idénticos a la versión anterior.
np.random.uniform(10, 40, CANTIDAD)
orden = np.random.permutation(CANTIDAD)
temps, etiquetas = temps[orden], etiquetas[orden]
corte = int(CANTIDAD * 0.8)
x_train, y_train = temps[:corte].reshape(-1, 1), etiquetas[:corte]
x_eval, y_eval = temps[corte:].reshape(-1, 1), etiquetas[corte:]

# 4) Modelo pequeño. Rescaling resta 25 para centrar la entrada (solo recibe la temperatura)
modelo = tf.keras.Sequential([
    tf.keras.Input(shape=(1,)),
    tf.keras.layers.Rescaling(scale=1.0, offset=-UMBRAL),
    tf.keras.layers.Dense(8, activation="relu"),
    tf.keras.layers.Dense(1, activation="sigmoid"),
])
modelo.compile(optimizer=tf.keras.optimizers.Adam(0.01),
               loss="binary_crossentropy", metrics=["accuracy"])

print("Entrenando el modelo...")
modelo.fit(x_train, y_train, epochs=300, batch_size=32, verbose=0)

# 5) Exactitud con los datos de evaluación
perdida, exactitud = modelo.evaluate(x_eval, y_eval, verbose=0)

# 6) Convertir a TensorFlow Lite y guardar
convertidor = tf.lite.TFLiteConverter.from_keras_model(modelo)
with contextlib.redirect_stdout(io.StringIO()):  # ocultar el texto largo de la conversión
    modelo_tflite = convertidor.convert()
with open("modelo.tflite", "wb") as f:
    f.write(modelo_tflite)
modelo.save("modelo.keras")  # copia del modelo Keras (no cambia el .tflite)

# 7) Resumen final
print("=" * 50)
print("RESUMEN DEL ENTRENAMIENTO")
print(f"Datos: {CSV_DATOS} - {CANTIDAD} filas (entrenamiento {len(x_train)}, evaluación {len(x_eval)})")
print(f"Exactitud de evaluación: {exactitud * 100:.2f} %")
print(f"Tamaño de modelo.tflite: {os.path.getsize('modelo.tflite')} bytes")
print("=" * 50)