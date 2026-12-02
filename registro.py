# registro.py - Guarda las lecturas, las alertas y las diferencias regla/modelo
import os
import json
from datetime import datetime

import pandas as pd

from configuracion import (CSV_LECTURAS, CSV_ALERTAS, CSV_DIFERENCIAS, DATOS_JS,
                           CARPETA_DATOS, MAX_LECTURAS_JS)

COLUMNAS = ["Fecha y hora", "Zona", "Temperatura (°C)", "Estado regla",
            "Puntaje modelo", "Estado modelo", "Coincide"]
FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"


def exportar_csv(df, ruta):
    """Guarda una tabla en CSV con ';', coma decimal y BOM (se abre bien en Excel)."""
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    df.to_csv(ruta, sep=";", decimal=",", encoding="utf-8-sig", index=False)


class Registro:
    def __init__(self, cargar_anterior=True):
        self.lecturas = []
        if cargar_anterior:
            self.cargar_historial()

    def cargar_historial(self):
        """Si ya existe datos/lecturas_almacen.csv, continúa ese historial."""
        if not os.path.exists(CSV_LECTURAS):
            return
        try:
            df = pd.read_csv(CSV_LECTURAS, sep=";", decimal=",", encoding="utf-8-sig")
            for _, f in df.iterrows():
                self.lecturas.append({
                    "fecha": datetime.strptime(str(f["Fecha y hora"]), FORMATO_FECHA),
                    "zona": f["Zona"],
                    "temp": float(f["Temperatura (°C)"]),
                    "regla": f["Estado regla"],
                    "puntaje": float(f["Puntaje modelo"]),
                    "modelo": f["Estado modelo"],
                    "coincide": f["Coincide"],
                })
        except Exception as error:
            print("No se pudo leer el historial anterior:", error)

    def registrar(self, zona, temp, puntaje, modelo, regla, fecha=None):
        lectura = {
            "fecha": (fecha or datetime.now()).replace(microsecond=0),
            "zona": zona,
            "temp": temp,
            "regla": regla,
            "puntaje": puntaje,
            "modelo": modelo,
            "coincide": "Sí" if regla == modelo else "No",
        }
        self.lecturas.append(lectura)
        return lectura

    # --- consultas ---
    def alertas(self):
        return [l for l in self.lecturas if l["regla"] == "ALERTA"]

    def diferencias(self):
        return [l for l in self.lecturas if l["coincide"] == "No"]

    def ultima(self, zona=None):
        datos = [l for l in self.lecturas if zona is None or l["zona"] == zona]
        return datos[-1] if datos else None

    # --- guardar ---
    def tabla(self, lecturas=None):
        lecturas = self.lecturas if lecturas is None else lecturas
        filas = [[l["fecha"].strftime(FORMATO_FECHA), l["zona"], l["temp"], l["regla"],
                  round(l["puntaje"], 4), l["modelo"], l["coincide"]] for l in lecturas]
        return pd.DataFrame(filas, columns=COLUMNAS)

    def exportar_historial(self, ruta=CSV_LECTURAS):
        """Exporta todo el historial a CSV (';' y BOM)."""
        exportar_csv(self.tabla(), ruta)
        return ruta

    def guardar(self):
        """Guarda los tres CSV en datos/ y datos_almacen.js para el tablero."""
        os.makedirs(CARPETA_DATOS, exist_ok=True)
        self.exportar_historial()
        alertas = self.tabla(self.alertas())[["Zona", "Fecha y hora", "Temperatura (°C)", "Puntaje modelo"]]
        exportar_csv(alertas, CSV_ALERTAS)
        exportar_csv(self.tabla(self.diferencias()), CSV_DIFERENCIAS)
        self.guardar_js()

    def guardar_js(self):
        """Escribe dashboard/datos_almacen.js con las últimas lecturas."""
        datos = [{
            "zone": l["zona"],
            "temp": l["temp"],
            "at": int(l["fecha"].timestamp()) * 1000,
            "prob": round(l["puntaje"], 4),
            "modelo": l["modelo"],
            "regla": l["regla"],
        } for l in self.lecturas[-MAX_LECTURAS_JS:]]
        os.makedirs(os.path.dirname(DATOS_JS), exist_ok=True)
        with open(DATOS_JS, "w", encoding="utf-8") as f:
            f.write("// Generado por registro.py - lecturas para Monitor_Temperatura_Mejorado.html\n")
            f.write("window.LECTURAS_PYTHON = " + json.dumps(datos, ensure_ascii=False) + ";\n")
