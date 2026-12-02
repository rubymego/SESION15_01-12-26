# generar_evidencias.py - Crea las imágenes, el reporte y la carpeta de entrega
# No abre ninguna ventana: dibuja el panel en memoria y lo guarda con cv2.imwrite.
import os
import sys
import shutil
import time
from datetime import datetime

import cv2
import numpy as np
import pandas as pd

import configuracion as cfg
from modelo_temperatura import cinco_pruebas, imprimir_pruebas, texto_puntaje
from monitor import Monitor, texto, texto_temp, numero, caja, colores_estado, FUENTE_TITULO
from registro import Registro, exportar_csv
from sensor_simulado import SensorSimulado

sys.stdout.reconfigure(encoding="utf-8")


def guardar(img, nombre):
    ruta = os.path.join(cfg.CARPETA_EVIDENCIAS, nombre)
    cv2.imwrite(ruta, img)
    print("  Imagen:", os.path.relpath(ruta, cfg.BASE))


def panel_con_lecturas(lecturas):
    """Arma un monitor de ejemplo (sin tocar el historial real) y devuelve su imagen."""
    monitor = Monitor(registro=Registro(cargar_anterior=False), sensor=SensorSimulado(semilla=7, usar_csv=False))
    for zona, temp in lecturas:
        monitor.nueva_lectura(zona, temp)
    return monitor


def tabla_como_imagen(filas):
    """Dibuja la tabla de las cinco pruebas como una imagen."""
    img = np.full((430, 900, 3), cfg.FONDO, dtype=np.uint8)
    caja(img, 20, 20, 880, 410, fondo=cfg.TARJETA, borde=cfg.DORADO, grosor=2)
    texto(img, "PRUEBAS DEL CLASIFICADOR - MODELO TFLITE", 46, 64, 0.7, cfg.DORADO, 2, FUENTE_TITULO)
    cols = [46, 210, 370, 560, 730]
    for x, cab in zip(cols, ["TEMPERATURA", "ESPERADO", "PUNTAJE REAL", "MOSTRADO", "COINCIDE"]):
        texto(img, cab, x, 108, 0.45, cfg.TEXTO_2)
    cv2.line(img, (46, 120), (854, 120), cfg.BORDE, 1)
    for i, f in enumerate(filas):
        y = 160 + i * 44
        esperado, mostrado = f["Estado esperado (regla >= 25,0)"], f["Estado mostrado"]
        texto_temp(img, f["Temperatura"], cols[0], y, 0.6)
        texto(img, esperado, cols[1], y, 0.6, colores_estado(esperado)[2])
        texto(img, texto_puntaje(f["Puntaje real"]).replace(".", ","), cols[2], y, 0.6)
        texto(img, mostrado, cols[3], y, 0.6, colores_estado(mostrado)[2])
        ok = f["Coincide"] == "Sí"
        texto(img, "SI" if ok else "NO", cols[4], y, 0.6, cfg.VERDE_TEXTO if ok else cfg.ROJO_TEXTO, 2)
    coinciden = sum(f["Coincide"] == "Sí" for f in filas)
    texto(img, f"Coincidieron {coinciden} de {len(filas)}  |  Regla: >= 25,0 = ALERTA  |  Modelo: P >= 0,5",
          46, 386, 0.55, cfg.VERDE_TEXTO if coinciden == len(filas) else cfg.ROJO_TEXTO)
    return img


def escribir_reporte(filas):
    tam = os.path.getsize(cfg.MODELO_TFLITE)
    coinciden = sum(f["Coincide"] == "Sí" for f in filas)
    lineas = [
        "REPORTE DE PRUEBAS - MONITOR DE TEMPERATURA DEL ALMACÉN",
        "SENATI - Seminario de Complementación Práctica II - HT-04",
        f"Fecha: {datetime.now():%d/%m/%Y %H:%M:%S}",
        "",
        f"Modelo: modelo.tflite ({tam} bytes)",
        "Regla: desde 25,0 °C es ALERTA | Modelo: puntaje >= 0,5 es ALERTA",
        "",
        f"{'Temperatura':<13}{'Esperado':<11}{'Puntaje real':<15}{'Mostrado':<11}Coincide",
        "-" * 58,
    ]
    for f in filas:
        lineas.append(f"{numero(f['Temperatura']) + ' °C':<13}{f['Estado esperado (regla >= 25,0)']:<11}"
                      f"{texto_puntaje(f['Puntaje real']).replace('.', ','):<15}{f['Estado mostrado']:<11}{f['Coincide']}")
    lineas += ["", f"Coincidieron {coinciden} de {len(filas)} lecturas."]
    os.makedirs(cfg.CARPETA_REPORTES, exist_ok=True)
    with open(cfg.REPORTE_PRUEBAS, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print("  Reporte:", os.path.relpath(cfg.REPORTE_PRUEBAS, cfg.BASE))


def copiar_entrega():
    os.makedirs(cfg.CARPETA_ENTREGA, exist_ok=True)
    archivos = [
        os.path.join(cfg.BASE, "entrenar.py"),
        os.path.join(cfg.BASE, "monitor.py"),
        cfg.MODELO_TFLITE,
        cfg.CSV_LECTURAS,
        cfg.TABLERO_HTML,
        cfg.DATOS_JS,  # va junto al HTML para que el tablero muestre las lecturas de Python
        cfg.CSV_ENTRENAMIENTO,    # los tres CSV de entrada
        cfg.CSV_PRUEBAS_ENTRADA,
        cfg.CSV_SIMULADAS,
    ]
    for ruta in archivos:
        if os.path.exists(ruta):
            shutil.copy2(ruta, cfg.CARPETA_ENTREGA)
            print("  Entrega:", os.path.basename(ruta))
        else:
            print("  Falta (no se copió):", os.path.relpath(ruta, cfg.BASE))


def main():
    os.makedirs(cfg.CARPETA_EVIDENCIAS, exist_ok=True)

    print("1) Panel en estado NORMAL")
    m = panel_con_lecturas([("Recepción", 23.4), ("Almacenamiento", 24.1), ("Despacho", 22.8)])
    guardar(m.dibujar(), "panel_normal.png")

    print("2) Panel en estado ALERTA")
    m = panel_con_lecturas([("Recepción", 24.2), ("Almacenamiento", 25.4), ("Despacho", 25.1),
                            ("Recepción", 25.3), ("Almacenamiento", 26.1), ("Despacho", 24.4)])
    m.seleccion = 1
    guardar(m.dibujar(), "panel_alerta.png")

    print("3) Cinco pruebas del clasificador")
    filas = cinco_pruebas()
    imprimir_pruebas(filas)
    m.pruebas, m.pruebas_hasta = filas, time.time() + 60
    guardar(m.dibujar(), "panel_pruebas.png")
    guardar(tabla_como_imagen(filas), "tabla_pruebas.png")
    exportar_csv(pd.DataFrame(filas), cfg.CSV_PRUEBAS)
    print("  CSV:", os.path.relpath(cfg.CSV_PRUEBAS, cfg.BASE))

    print("4) Reporte")
    escribir_reporte(filas)

    print("5) Carpeta de entrega")
    copiar_entrega()
    print("Evidencias listas.")


if __name__ == "__main__":
    main()
