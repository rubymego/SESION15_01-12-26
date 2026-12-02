# crear_imagenes_prueba.py - Imágenes térmicas simuladas para el "Diagnóstico por imagen" del tablero
# Crea en imagenes/ tres imágenes de 640x480 (fondo azul y una mancha caliente con cv2.applyColorMap)
# y, si no existe, datos/lecturas_simuladas_almacen.csv para probar "Cargar CSV".
import os
import sys
from datetime import datetime, timedelta

import cv2
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.abspath(__file__))
CARPETA = os.path.join(BASE, "imagenes")
CSV_EJEMPLO = os.path.join(BASE, "datos", "lecturas_simuladas_almacen.csv")

# Mismas constantes que la página web
TEMP_MIN_IMAGEN, TEMP_MAX_IMAGEN = 15.0, 35.0

# nombre de archivo, temperatura que se busca y valor de gris de la mancha (0-255, antes del mapa de color;
# acepta decimales porque el ruido de la mancha reparte el valor entre dos niveles de gris)
IMAGENES = [
    ("termica_normal.png", 23.5, 122.6),
    ("termica_limite.png", 25.0, 128.3),
    ("termica_alerta.png", 27.5, 139),
]


def crear_imagen(valor_mancha, semilla):
    """Fondo frío (azul) con una mancha caliente redonda y borde suave."""
    azar = np.random.default_rng(semilla)
    alto, ancho = 480, 640
    # Fondo: degradado suave de gris 15 a 45 (queda azul con COLORMAP_JET)
    fondo = np.tile(np.linspace(15, 45, ancho), (alto, 1))
    gris = fondo + azar.normal(0, 2, (alto, ancho))
    # Mancha caliente: círculo de radio 95 con el valor indicado y borde difuminado
    mascara = np.zeros((alto, ancho), np.float32)
    cv2.circle(mascara, (330, 240), 95, 1.0, -1)
    mascara = cv2.GaussianBlur(mascara, (0, 0), 12)
    mancha = valor_mancha + azar.normal(0, 1.5, (alto, ancho))
    gris = gris * (1 - mascara) + mancha * mascara
    gris = np.clip(gris, 0, 255).astype(np.uint8)
    return cv2.applyColorMap(gris, cv2.COLORMAP_JET)


def estimar_temperatura(img_bgr):
    """Copia en Python del algoritmo de la página (para comprobar el resultado)."""
    alto, ancho = img_bgr.shape[:2]
    nuevo_ancho = min(200, ancho)
    nuevo_alto = max(1, round(alto * nuevo_ancho / ancho))
    img = cv2.resize(img_bgr, (nuevo_ancho, nuevo_alto), interpolation=cv2.INTER_AREA)
    rgb = img[:, :, ::-1].reshape(-1, 3).astype(float) / 255
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    mx, mn = rgb.max(axis=1), rgb.min(axis=1)
    d = mx - mn
    s = np.where(mx > 0, d / np.where(mx > 0, mx, 1), 0)
    validos = (s >= 0.35) & (mx >= 0.25) & (d > 0)       # fuera grises, negros y blancos
    r, g, b, mx, d = r[validos], g[validos], b[validos], mx[validos], d[validos]
    tono = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    tono = np.where(tono >= 300, 0, np.minimum(tono, 240))  # rojos de 300-360 cuentan como rojo
    temps = TEMP_MIN_IMAGEN + (240 - tono) / 240 * (TEMP_MAX_IMAGEN - TEMP_MIN_IMAGEN)
    if len(temps) < 0.02 * nuevo_ancho * nuevo_alto:
        return None
    temps = np.sort(temps)[::-1]
    top = temps[:max(1, int(np.ceil(len(temps) * 0.05)))]
    return round(float(top.mean()), 1)


def crear_csv_ejemplo():
    """120 lecturas simuladas de las tres zonas con el formato del tablero."""
    azar = np.random.default_rng(15)
    zonas = ["Recepción", "Almacenamiento", "Despacho"]
    actual = {"Recepción": 23.6, "Almacenamiento": 24.4, "Despacho": 23.0}
    inicio = datetime(2026, 12, 1, 8, 0, 0)
    lineas = ["Fecha y hora;Zona;Temperatura (°C);Estado;Modelo;Regla vs modelo"]
    for i in range(40):
        for j, zona in enumerate(zonas):
            t = actual[zona] + 0.06 * (24.3 - actual[zona]) + azar.normal(0, 0.35)
            t = round(float(np.clip(t, 20, 28)), 1)
            actual[zona] = t
            fecha = inicio + timedelta(minutes=5 * i, seconds=j)
            estado = "ALERTA" if t >= 25.0 else "NORMAL"
            lineas.append(f"{fecha:%d/%m/%Y %H:%M:%S};{zona};{str(t).replace('.', ',')};{estado};—;—")
    with open(CSV_EJEMPLO, "w", encoding="utf-8-sig", newline="") as f:
        f.write("\r\n".join(lineas) + "\r\n")
    print(f"CSV de ejemplo creado: datos/lecturas_simuladas_almacen.csv ({len(lineas) - 1} lecturas)")


def main():
    os.makedirs(CARPETA, exist_ok=True)
    print("Imagen               Buscado   Estimado   Diferencia")
    for i, (nombre, buscado, valor) in enumerate(IMAGENES):
        img = crear_imagen(valor, semilla=i + 1)
        cv2.imwrite(os.path.join(CARPETA, nombre), img)
        estimado = estimar_temperatura(img)
        ok = "OK" if estimado is not None and abs(estimado - buscado) <= 0.5 else "FUERA"
        print(f"{nombre:<20} {buscado:>5.1f} °C  {estimado:>5.1f} °C   {estimado - buscado:+.1f}  {ok}")
    if os.path.exists(CSV_EJEMPLO):
        print("Ya existe datos/lecturas_simuladas_almacen.csv (no se cambia).")
    else:
        crear_csv_ejemplo()


if __name__ == "__main__":
    main()
