# monitor.py - Panel completo de OpenCV con las tres zonas a la vez
# Uso:
#   python monitor.py                       -> abre el panel completo
#   python monitor.py Almacenamiento 24,9   -> una lectura puntual por consola
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

import configuracion as cfg
from configuracion import ZONAS, UMBRAL
from modelo_temperatura import predecir, estado_regla, cinco_pruebas, imprimir_pruebas, texto_puntaje
from registro import Registro
from sensor_simulado import SensorSimulado

sys.stdout.reconfigure(encoding="utf-8")  # para que se vean las tildes en la terminal

FUENTE = cv2.FONT_HERSHEY_SIMPLEX
FUENTE_TITULO = cv2.FONT_HERSHEY_DUPLEX


# ---------------- Ayudas para dibujar ----------------
def quitar_tildes(texto):
    # Las fuentes de OpenCV no tienen tildes ni ñ, por eso se quitan al dibujar
    return "".join(c for c in unicodedata.normalize("NFD", str(texto)) if unicodedata.category(c) != "Mn")


def ancho(txt, tam, grosor=1, fuente=FUENTE):
    return cv2.getTextSize(quitar_tildes(txt), fuente, tam, grosor)[0][0]


def texto(img, txt, x, y, tam=0.5, color=cfg.TEXTO, grosor=1, fuente=FUENTE, derecha=False):
    if derecha:  # x es el borde derecho
        x = x - ancho(txt, tam, grosor, fuente)
    cv2.putText(img, quitar_tildes(txt), (int(x), int(y)), fuente, tam, color, grosor, cv2.LINE_AA)


def numero(valor, decimales=1):
    return f"{valor:.{decimales}f}".replace(".", ",")


def decimales_temp(temp):
    # 1 decimal normalmente; 2 si la lectura los tiene (ej. 24,97)
    return 1 if round(temp, 1) == round(temp, 2) else 2


def texto_temp(img, temp, x, y, tam=0.5, color=cfg.TEXTO, grosor=1, fuente=FUENTE):
    """Dibuja '24,9 °C'. putText no tiene el símbolo °, se hace con un circulito."""
    num = numero(temp, decimales_temp(temp))
    texto(img, num, x, y, tam, color, grosor, fuente)
    w, h = cv2.getTextSize(num, fuente, tam, grosor)[0]
    r = max(2, int(3.5 * tam))
    cx = x + w + r + 3
    cv2.circle(img, (int(cx), int(y - h + r)), r, color, max(1, grosor - 1), cv2.LINE_AA)
    xc = cx + r + 3
    texto(img, "C", xc, y, tam, color, grosor, fuente)
    return xc + ancho("C", tam, grosor, fuente)  # x donde termina


def caja(img, x1, y1, x2, y2, fondo=None, borde=None, r=12, grosor=1):
    """Rectángulo con esquinas redondeadas (relleno y/o borde)."""
    if fondo is not None:
        cv2.rectangle(img, (x1 + r, y1), (x2 - r, y2), fondo, -1)
        cv2.rectangle(img, (x1, y1 + r), (x2, y2 - r), fondo, -1)
        for cx, cy in ((x1 + r, y1 + r), (x2 - r, y1 + r), (x1 + r, y2 - r), (x2 - r, y2 - r)):
            cv2.circle(img, (cx, cy), r, fondo, -1, cv2.LINE_AA)
    if borde is not None:
        cv2.line(img, (x1 + r, y1), (x2 - r, y1), borde, grosor, cv2.LINE_AA)
        cv2.line(img, (x1 + r, y2), (x2 - r, y2), borde, grosor, cv2.LINE_AA)
        cv2.line(img, (x1, y1 + r), (x1, y2 - r), borde, grosor, cv2.LINE_AA)
        cv2.line(img, (x2, y1 + r), (x2, y2 - r), borde, grosor, cv2.LINE_AA)
        cv2.ellipse(img, (x1 + r, y1 + r), (r, r), 180, 0, 90, borde, grosor, cv2.LINE_AA)
        cv2.ellipse(img, (x2 - r, y1 + r), (r, r), 270, 0, 90, borde, grosor, cv2.LINE_AA)
        cv2.ellipse(img, (x1 + r, y2 - r), (r, r), 90, 0, 90, borde, grosor, cv2.LINE_AA)
        cv2.ellipse(img, (x2 - r, y2 - r), (r, r), 0, 0, 90, borde, grosor, cv2.LINE_AA)


def titulo_seccion(img, txt, x1, y1, x2):
    texto(img, txt, x1 + 20, y1 + 32, 0.55, cfg.DORADO, 1, FUENTE_TITULO)
    cv2.line(img, (x1 + 20, y1 + 46), (x2 - 20, y1 + 46), cfg.LINEA, 1)


def colores_estado(estado):
    """Devuelve (color fuerte, fondo, texto) según NORMAL o ALERTA."""
    if estado == "ALERTA":
        return cfg.ROJO, cfg.ROJO_FONDO, cfg.ROJO_TEXTO
    return cfg.VERDE, cfg.VERDE_FONDO, cfg.VERDE_TEXTO


# ---------------- Monitor ----------------
class Monitor:
    def __init__(self, registro=None, sensor=None):
        self.registro = registro if registro is not None else Registro()
        self.sensor = sensor if sensor is not None else SensorSimulado()
        self.seleccion = 0                 # índice de la zona seleccionada
        self.modo = "AUTOMATICO"
        self.ultimo_auto = 0.0
        self.pruebas = None                # resultado de la tecla T
        self.pruebas_hasta = 0.0
        self.mensaje = ""
        self.mensaje_hasta = 0.0
        self.imagen = None
        # Si hay historial, cada zona empieza desde su última lectura
        self.actual = {z: self.registro.ultima(z) for z in ZONAS}
        for z in ZONAS:
            if self.actual[z]:
                self.sensor.fijar(z, self.actual[z]["temp"])

    # --- lecturas ---
    def nueva_lectura(self, zona, temp):
        puntaje, modelo = predecir(temp)
        regla = estado_regla(temp)
        l = self.registro.registrar(zona, temp, puntaje, modelo, regla)
        self.actual[zona] = l
        marca = "OK" if l["coincide"] == "Sí" else "DISCREPANCIA"
        print(f"[{l['fecha']:%H:%M:%S}] {zona:<15}{temp:>6.{decimales_temp(temp)}f} °C | regla {regla} | "
              f"modelo {modelo} (P={puntaje:.4f}) | {marca}")
        return l

    def ciclo_automatico(self):
        for zona in ZONAS:
            self.nueva_lectura(zona, self.sensor.leer(zona))
        self.registro.guardar()
        self.ultimo_auto = time.time()

    def cambiar_manual(self, delta):
        zona = ZONAS[self.seleccion]
        self.modo = "MANUAL"
        base = self.actual[zona]["temp"] if self.actual[zona] else self.sensor.actual[zona]
        temp = round(min(100.0, max(-50.0, base + delta)), 1)
        self.sensor.fijar(zona, temp)   # al volver a automático sigue desde aquí
        self.nueva_lectura(zona, temp)
        self.registro.guardar()

    def avisar(self, txt, segundos=3):
        self.mensaje = txt
        self.mensaje_hasta = time.time() + segundos
        print(txt)

    # --- teclas ---
    def procesar_tecla(self, tecla):
        """Devuelve False cuando hay que cerrar."""
        if ord("A") <= tecla <= ord("Z"):              # mayúscula -> minúscula (Bloq Mayús)
            tecla = tecla + 32
        if tecla in (ord("q"), ord("Q"), 27):          # Q o Esc
            return False
        if tecla in (ord("w"), ord("W")):
            self.cambiar_manual(+0.1)
        elif tecla in (ord("s"), ord("S")):
            self.cambiar_manual(-0.1)
        elif tecla in (ord("1"), ord("2"), ord("3")):
            self.seleccion = tecla - ord("1")
            self.avisar(f"Zona seleccionada: {ZONAS[self.seleccion]}")
        elif tecla in (ord("a"), ord("A")):
            self.modo = "AUTOMATICO"
            self.ultimo_auto = 0.0                     # lectura inmediata
            self.avisar("Modo automático activado")
        elif tecla in (ord("t"), ord("T")):
            if self.pruebas and time.time() < self.pruebas_hasta:
                self.pruebas_hasta = 0.0               # T otra vez oculta la tabla
            else:
                print("\nPRUEBAS DEL CLASIFICADOR (cinco lecturas)")
                self.pruebas = cinco_pruebas()
                imprimir_pruebas(self.pruebas)
                print()
                self.pruebas_hasta = time.time() + 10
        elif tecla in (ord("h"), ord("H")):
            self.registro.guardar_js()          # primero se actualizan las lecturas del tablero
            if cfg.abrir_tablero():
                self.avisar("Tablero HTML abierto en el navegador")
            else:
                self.avisar("No se encontró el tablero HTML (mira la ruta en la terminal)")
        elif tecla in (ord("e"), ord("E")):
            self.registro.guardar()
            self.avisar(f"Historial exportado: datos/lecturas_almacen.csv ({len(self.registro.lecturas)} lecturas)")
        elif tecla in (ord("g"), ord("G")):
            self.guardar_captura()
        return True

    def guardar_captura(self):
        Path(cfg.CARPETA_EVIDENCIAS).mkdir(exist_ok=True)
        nombre = f"captura_monitor_{datetime.now():%Y%m%d_%H%M%S}.png"
        img = self.imagen if self.imagen is not None else self.dibujar()
        cv2.imwrite(str(Path(cfg.CARPETA_EVIDENCIAS) / nombre), img)
        self.avisar(f"Captura guardada: evidencias/{nombre}")

    # --- dibujo ---
    def dibujar(self, ahora=None):
        ahora = ahora or datetime.now()
        img = np.full((cfg.ALTO, cfg.ANCHO, 3), cfg.FONDO, dtype=np.uint8)
        self.dibujar_encabezado(img, ahora)
        for i, zona in enumerate(ZONAS):
            self.dibujar_tarjeta(img, i, zona)
        self.dibujar_controles(img, 32, 372, 460, 686)
        self.dibujar_alertas(img, 476, 372, 860, 686)
        self.dibujar_estado(img, 876, 372, 1248, 686)
        self.dibujar_pie(img)
        if self.pruebas and time.time() < self.pruebas_hasta:
            self.dibujar_pruebas(img)
        self.imagen = img
        return img

    def dibujar_encabezado(self, img, ahora):
        # Degradado de verde oscuro a negro (izquierda a derecha)
        t = np.linspace(0, 1, cfg.ANCHO).reshape(1, -1, 1)
        inicio = np.array(cfg.VERDE_OSCURO, dtype=float).reshape(1, 1, 3)
        fin = np.array(cfg.FONDO, dtype=float).reshape(1, 1, 3)
        img[0:86] = (inicio * (1 - t) + fin * t).astype(np.uint8)
        cv2.line(img, (0, 87), (cfg.ANCHO, 87), cfg.DORADO, 2)
        texto(img, "MONITOR INTELIGENTE DE TEMPERATURA", 32, 44, 0.95, cfg.TEXTO, 2, FUENTE_TITULO)
        texto(img, "Sistema de control de almacén - TensorFlow Lite", 34, 72, 0.55, cfg.TEXTO_2)
        texto(img, ahora.strftime("%H:%M:%S"), 1248, 46, 0.95, cfg.DORADO, 2, FUENTE_TITULO, derecha=True)
        texto(img, ahora.strftime("%d/%m/%Y"), 1248, 72, 0.55, cfg.TEXTO_2, derecha=True)

    def dibujar_tarjeta(self, img, i, zona):
        x1, y1, w, h = 32 + i * 412, 104, 392, 252
        x2, y2 = x1 + w, y1 + h
        seleccionada = i == self.seleccion
        caja(img, x1, y1, x2, y2, fondo=cfg.TARJETA)
        caja(img, x1, y1, x2, y2, borde=cfg.DORADO if seleccionada else cfg.BORDE, grosor=2 if seleccionada else 1)

        # Número de tecla y nombre de la zona
        texto(img, str(i + 1), x1 + 22, y1 + 36, 0.6, cfg.DORADO, 2, FUENTE_TITULO)
        texto(img, quitar_tildes(zona).upper(), x1 + 44, y1 + 36, 0.6, cfg.TEXTO_2, 1, FUENTE_TITULO)
        if seleccionada:
            texto(img, "SELECCIONADA", x2 - 70, y1 + 36, 0.4, cfg.DORADO, 1, derecha=True)

        l = self.actual[zona]
        if l is None:
            cv2.circle(img, (x2 - 36, y1 + 31), 11, cfg.BORDE, -1, cv2.LINE_AA)
            texto(img, "Esperando lectura...", x1 + 22, y1 + 120, 0.7, cfg.TEXTO_2)
            return
        fuerte, fondo, claro = colores_estado(l["modelo"])

        # Círculo indicador
        cv2.circle(img, (x2 - 36, y1 + 31), 15, fondo, -1, cv2.LINE_AA)
        cv2.circle(img, (x2 - 36, y1 + 31), 10, fuerte, -1, cv2.LINE_AA)

        # Temperatura grande
        texto_temp(img, l["temp"], x1 + 22, y1 + 112, 2.0, cfg.TEXTO, 3, FUENTE_TITULO)

        # Insignia NORMAL / ALERTA
        caja(img, x1 + 22, y1 + 126, x1 + 152, y1 + 158, fondo=fondo, borde=fuerte, r=16)
        texto(img, l["modelo"], x1 + 87 - ancho(l["modelo"], 0.6, 2, FUENTE_TITULO) // 2, y1 + 150,
              0.6, claro, 2, FUENTE_TITULO)

        # Barra de 15 a 35 °C con la marca dorada en 25 °C
        bx1, bx2, by = x1 + 170, x2 - 22, y1 + 142
        pos = lambda t: int(bx1 + (min(max(t, 15), 35) - 15) / 20 * (bx2 - bx1))
        cv2.line(img, (bx1, by), (bx2, by), cfg.LINEA, 6, cv2.LINE_AA)
        cv2.line(img, (bx1, by), (pos(l["temp"]), by), fuerte, 6, cv2.LINE_AA)
        cv2.line(img, (pos(UMBRAL), by - 9), (pos(UMBRAL), by + 9), cfg.DORADO, 2)
        texto(img, "25", pos(UMBRAL) - 8, by + 26, 0.4, cfg.DORADO)

        # Puntaje, regla vs modelo y hora
        cv2.line(img, (x1 + 22, y1 + 178), (x2 - 22, y1 + 178), cfg.LINEA, 1)
        texto(img, "Puntaje del modelo:", x1 + 22, y1 + 202, 0.5, cfg.TEXTO_2)
        texto(img, numero(l["puntaje"], 4), x2 - 22, y1 + 202, 0.55, cfg.TEXTO, 1, derecha=True)
        color_cmp = cfg.TEXTO_2 if l["coincide"] == "Sí" else cfg.ROJO_TEXTO
        texto(img, f"Regla: {l['regla']} | Modelo: {l['modelo']}", x1 + 22, y1 + 224, 0.48, color_cmp)
        texto(img, f"Hora: {l['fecha']:%H:%M:%S}", x1 + 22, y1 + 244, 0.45, cfg.TEXTO_2)
        if l["coincide"] != "Sí":
            texto(img, "DISCREPANCIA", x2 - 22, y1 + 244, 0.45, cfg.ROJO_TEXTO, 1, derecha=True)

    def dibujar_controles(self, img, x1, y1, x2, y2):
        caja(img, x1, y1, x2, y2, fondo=cfg.TARJETA, borde=cfg.BORDE)
        titulo_seccion(img, "CONTROLES DEL MONITOR", x1, y1, x2)
        columnas = [
            [("W", "Subir 0,1 (manual)"), ("S", "Bajar 0,1 (manual)"), ("1", "Recepción"),
             ("2", "Almacenamiento"), ("3", "Despacho"), ("A", "Modo automático")],
            [("T", "Cinco pruebas"), ("H", "Tablero HTML"), ("E", "Exportar CSV"),
             ("G", "Captura"), ("Q", "Salir (o Esc)")],
        ]
        for c, filas in enumerate(columnas):
            for f, (tecla, desc) in enumerate(filas):
                x, y = x1 + 20 + c * 212, y1 + 66 + f * 38
                caja(img, x, y, x + 28, y + 26, fondo=cfg.FONDO, borde=cfg.DORADO, r=6)
                texto(img, tecla, x + 14 - ancho(tecla, 0.5, 1) // 2, y + 19, 0.5, cfg.DORADO, 1)
                texto(img, desc, x + 38, y + 19, 0.47, cfg.TEXTO)

    def dibujar_alertas(self, img, x1, y1, x2, y2):
        caja(img, x1, y1, x2, y2, fondo=cfg.TARJETA, borde=cfg.BORDE)
        titulo_seccion(img, "ALERTAS RECIENTES", x1, y1, x2)
        recientes = self.registro.alertas()[-5:][::-1]   # las últimas 5, la más nueva arriba
        if not recientes:
            texto(img, "Sin alertas por ahora.", x1 + 20, y1 + 84, 0.5, cfg.TEXTO_2)
            return
        for i, a in enumerate(recientes):
            y = y1 + 62 + i * 48
            caja(img, x1 + 16, y, x2 - 16, y + 40, fondo=(24, 18, 28), borde=(52, 40, 120), r=8)
            cv2.circle(img, (x1 + 30, y + 20), 5, cfg.ROJO, -1, cv2.LINE_AA)
            texto(img, a["fecha"].strftime("%H:%M:%S"), x1 + 42, y + 26, 0.45, cfg.TEXTO_2)
            texto(img, a["zona"], x1 + 120, y + 26, 0.47, cfg.TEXTO)
            texto_temp(img, a["temp"], x1 + 250, y + 26, 0.5, cfg.ROJO_TEXTO, 1)
            texto(img, "P=" + numero(a["puntaje"], 2), x2 - 24, y + 26, 0.42, cfg.TEXTO_2, derecha=True)

    def dibujar_estado(self, img, x1, y1, x2, y2):
        caja(img, x1, y1, x2, y2, fondo=cfg.TARJETA, borde=cfg.BORDE)
        titulo_seccion(img, "ESTADO DEL SISTEMA", x1, y1, x2)
        ultima = self.registro.ultima()
        discrepancias = len(self.registro.diferencias())
        filas = [
            ("Modelo", "TensorFlow Lite", cfg.TEXTO),
            ("Estado", "CARGADO", cfg.VERDE_TEXTO),
            ("Última lectura", ultima["fecha"].strftime("%H:%M:%S") if ultima else "-", cfg.TEXTO),
            ("Total de lecturas", str(len(self.registro.lecturas)), cfg.TEXTO),
            ("Total de alertas", str(len(self.registro.alertas())), cfg.ROJO_TEXTO),
            ("Discrepancias regla/modelo", str(discrepancias), cfg.ROJO_TEXTO if discrepancias else cfg.VERDE_TEXTO),
            ("Modo", self.modo, cfg.DORADO),
            ("Umbral", None, cfg.TEXTO),
            ("Zona seleccionada", ZONAS[self.seleccion], cfg.DORADO),
        ]
        for i, (etiqueta, valor, color) in enumerate(filas):
            y = y1 + 74 + i * 26
            texto(img, etiqueta, x1 + 20, y, 0.47, cfg.TEXTO_2)
            if valor is None:  # el umbral lleva el símbolo °
                w = ancho("25,0", 0.5) + 24
                texto_temp(img, UMBRAL, x2 - 20 - w, y, 0.5, color)
            else:
                texto(img, valor, x2 - 20, y, 0.5, color, 1, derecha=True)

    def dibujar_pie(self, img):
        cv2.line(img, (32, 696), (1248, 696), cfg.LINEA, 1)
        if self.mensaje and time.time() < self.mensaje_hasta:
            texto(img, self.mensaje, 32, 714, 0.47, cfg.DORADO)
        elif self.modo == "AUTOMATICO":
            origen = "lecturas_simuladas_almacen.csv" if self.sensor.origen == "CSV" else "lecturas aleatorias"
            texto(img, f"Modo automático: una lectura por zona cada 1,5 s ({origen})", 32, 714, 0.45, cfg.TEXTO_2)
        else:
            texto(img, "Modo manual: W/S cambian la zona seleccionada, A vuelve a automático", 32, 714, 0.45, cfg.TEXTO_2)
        texto(img, "Regla: >= 25,0 = ALERTA  |  Modelo: P >= 0,5 = ALERTA", 1248, 714, 0.45, cfg.TEXTO_2, derecha=True)

    def dibujar_pruebas(self, img):
        # Capa oscura encima del panel con la tabla de las cinco pruebas
        cv2.addWeighted(img, 0.35, np.zeros_like(img), 0.65, 0, dst=img)
        x1, y1, x2, y2 = 250, 150, 1030, 560
        caja(img, x1, y1, x2, y2, fondo=cfg.TARJETA, borde=cfg.DORADO, grosor=2)
        texto(img, "PRUEBAS DEL CLASIFICADOR - CINCO LECTURAS", x1 + 30, y1 + 44, 0.7, cfg.DORADO, 2, FUENTE_TITULO)
        cols = [x1 + 30, x1 + 200, x1 + 360, x1 + 530, x1 + 680]
        for x, cab in zip(cols, ["Temperatura", "Esperado", "Puntaje real", "Mostrado", "Coincide"]):
            texto(img, cab.upper(), x, y1 + 92, 0.45, cfg.TEXTO_2)
        cv2.line(img, (x1 + 30, y1 + 106), (x2 - 30, y1 + 106), cfg.BORDE, 1)
        for i, f in enumerate(self.pruebas):
            y = y1 + 146 + i * 44
            esperado, mostrado = f["Estado esperado (regla >= 25,0)"], f["Estado mostrado"]
            texto_temp(img, f["Temperatura"], cols[0], y, 0.6, cfg.TEXTO, 1)
            texto(img, esperado, cols[1], y, 0.6, colores_estado(esperado)[2])
            texto(img, texto_puntaje(f["Puntaje real"]).replace(".", ","), cols[2], y, 0.6, cfg.TEXTO)
            texto(img, mostrado, cols[3], y, 0.6, colores_estado(mostrado)[2])
            ok = f["Coincide"] == "Sí"
            texto(img, "SI" if ok else "NO", cols[4], y, 0.6, cfg.VERDE_TEXTO if ok else cfg.ROJO_TEXTO, 2)
            cv2.line(img, (x1 + 30, y + 16), (x2 - 30, y + 16), cfg.LINEA, 1)
        coinciden = sum(f["Coincide"] == "Sí" for f in self.pruebas)
        color = cfg.VERDE_TEXTO if coinciden == len(self.pruebas) else cfg.ROJO_TEXTO
        texto(img, f"Coincidieron {coinciden} de {len(self.pruebas)}", x1 + 30, y2 - 30, 0.7, color, 2, FUENTE_TITULO)
        texto(img, "T para cerrar", x2 - 30, y2 - 30, 0.5, cfg.TEXTO_2, derecha=True)


# ---------------- Panel en ventana ----------------
def mostrar(img):
    w, h = int(cfg.ANCHO * cfg.ESCALA_VENTANA), int(cfg.ALTO * cfg.ESCALA_VENTANA)
    cv2.imshow(cfg.VENTANA, cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA))


def ejecutar_panel():
    monitor = Monitor()
    print("Monitor iniciado. Teclas: W/S temperatura, 1-3 zona, A automático, T pruebas,")
    print("H tablero, E exportar, G captura, Q o Esc salir.\n")
    cv2.namedWindow(cfg.VENTANA, cv2.WINDOW_AUTOSIZE)
    try:
        while True:
            if monitor.modo == "AUTOMATICO" and time.time() - monitor.ultimo_auto >= cfg.INTERVALO_AUTO:
                monitor.ciclo_automatico()
            mostrar(monitor.dibujar())
            tecla = cv2.waitKey(30) & 0xFF
            # Si cerraron la ventana con la X también se sale
            if cv2.getWindowProperty(cfg.VENTANA, cv2.WND_PROP_VISIBLE) < 1:
                break
            if tecla != 255 and not monitor.procesar_tecla(tecla):
                break
    finally:
        monitor.registro.guardar()   # al cerrar se guarda todo
        cv2.destroyAllWindows()
        print(f"\nMonitor cerrado. {len(monitor.registro.lecturas)} lecturas guardadas en datos/ "
              f"y dashboard/datos_almacen.js")


# ---------------- Lectura puntual por consola ----------------
def validar_zona(txt):
    for zona in ZONAS:
        if quitar_tildes(txt.strip()).lower() == quitar_tildes(zona).lower():
            return zona
    return None


def validar_temp(txt):
    try:
        temp = float(txt.strip().replace(",", "."))
    except ValueError:
        return None
    return round(temp, 2) if -50 <= temp <= 100 else None


def lectura_puntual(zona_txt, temp_txt):
    zona, temp = validar_zona(zona_txt), validar_temp(temp_txt)
    if zona is None:
        print(f"La zona '{zona_txt}' no existe. Usa Recepción, Almacenamiento o Despacho.")
        return
    if temp is None:
        print(f"La temperatura '{temp_txt}' no es válida. Debe ser un número entre -50 y 100.")
        return
    monitor = Monitor(sensor=SensorSimulado(usar_csv=False))
    monitor.nueva_lectura(zona, temp)
    monitor.registro.guardar()
    print("Lectura guardada en datos/lecturas_almacen.csv")


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        lectura_puntual(sys.argv[1], sys.argv[2])
    elif len(sys.argv) == 2:
        print("Uso: python monitor.py <zona> <temperatura>   (ejemplo: python monitor.py Almacenamiento 24,9)")
    else:
        ejecutar_panel()
