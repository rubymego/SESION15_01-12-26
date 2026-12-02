# configuracion.py - Constantes del proyecto (umbral, zonas, rutas, colores y ventana)
import os
import webbrowser
from pathlib import Path

# Regla del almacén: desde 25,0 °C es ALERTA
UMBRAL = 25.0
# Regla del modelo: puntaje >= 0,5 es ALERTA
UMBRAL_PUNTAJE = 0.5
ZONAS = ["Recepción", "Almacenamiento", "Despacho"]

# Rutas (todas a partir de la carpeta del proyecto)
BASE = os.path.dirname(os.path.abspath(__file__))
MODELO_TFLITE = os.path.join(BASE, "modelo.tflite")
MODELO_KERAS = os.path.join(BASE, "modelo.keras")
CARPETA_DATOS = os.path.join(BASE, "datos")
CARPETA_DASHBOARD = os.path.join(BASE, "dashboard")
CARPETA_EVIDENCIAS = os.path.join(BASE, "evidencias")
CARPETA_REPORTES = os.path.join(BASE, "reportes")
CARPETA_ENTREGA = os.path.join(BASE, "entrega")

# CSV de entrada (los crea generar_datos.py)
CSV_ENTRENAMIENTO = os.path.join(CARPETA_DATOS, "entrenamiento_temperaturas.csv")   # entrenar.py
CSV_PRUEBAS_ENTRADA = os.path.join(CARPETA_DATOS, "pruebas_entrada.csv")             # las cinco pruebas
CSV_SIMULADAS = os.path.join(CARPETA_DATOS, "lecturas_simuladas_almacen.csv")        # sensor_simulado.py

# CSV de salida (los escribe registro.py)
CSV_LECTURAS = os.path.join(CARPETA_DATOS, "lecturas_almacen.csv")
CSV_ALERTAS = os.path.join(CARPETA_DATOS, "alertas_almacen.csv")
CSV_DIFERENCIAS = os.path.join(CARPETA_DATOS, "diferencias_regla_modelo.csv")
CSV_PRUEBAS = os.path.join(CARPETA_EVIDENCIAS, "pruebas_resultados.csv")
REPORTE_PRUEBAS = os.path.join(CARPETA_REPORTES, "reporte_pruebas.txt")
DATOS_JS = os.path.join(CARPETA_DASHBOARD, "datos_almacen.js")

# Tablero HTML: ruta calculada con pathlib desde la carpeta del proyecto
CARPETA_PROYECTO = Path(__file__).resolve().parent
TABLERO_HTML = CARPETA_PROYECTO / "dashboard" / "Monitor_Temperatura_Mejorado.html"


def abrir_tablero():
    """Abre el tablero HTML en el navegador. Devuelve True si se pudo abrir."""
    ruta = TABLERO_HTML
    if not ruta.exists():
        print(f"No se encontró el tablero HTML. Ruta buscada: {ruta}")
        return False
    try:
        os.startfile(str(ruta))          # Windows: lo abre con el navegador predeterminado
    except (AttributeError, OSError):    # otro sistema o si startfile falla
        webbrowser.open(ruta.as_uri())
    print(f"Tablero abierto: {ruta}")
    return True

# Ventana del panel
VENTANA = "Monitor Inteligente de Temperatura"
ANCHO, ALTO = 1280, 720      # tamaño de la imagen base
ESCALA_VENTANA = 0.8         # se muestra a 1024 x 576 para que quepa en pantalla
INTERVALO_AUTO = 1.5         # segundos entre lecturas en modo automático
MAX_LECTURAS_JS = 500        # lecturas que se pasan al tablero HTML

# Colores en BGR (OpenCV usa azul, verde, rojo) - mismos tonos del tablero HTML
FONDO = (12, 15, 10)          # #0a0f0c negro verdoso
TARJETA = (21, 25, 17)        # #111915
BORDE = (49, 58, 43)          # #2b3a31
LINEA = (42, 49, 36)          # #24312a
TEXTO = (226, 239, 243)       # #f3efe2
TEXTO_2 = (175, 184, 169)     # #a9b8af
DORADO = (42, 166, 212)       # #d4a62a
VERDE_OSCURO = (69, 90, 15)   # #0f5a45
VERDE = (153, 211, 52)        # #34d399
VERDE_FONDO = (55, 74, 15)    # #0f4a37
VERDE_TEXTO = (183, 231, 110) # #6ee7b7
ROJO = (68, 68, 239)          # #ef4444
ROJO_FONDO = (34, 29, 90)     # #5a1d22
ROJO_TEXTO = (164, 164, 253)  # #fda4a4
