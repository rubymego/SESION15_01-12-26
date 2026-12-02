# panel_alertas.py - SEGUNDO DISEÑO: estado NORMAL/ALERTA por regla e historial corto
# Teclas: W = sube 0,1 °C, S = baja 0,1 °C, I = escribir temperatura en la terminal, Q = salir
import cv2
import numpy as np

UMBRAL = 25.0
ALTO, ANCHO = 450, 750
zona = "Almacenamiento"
temperatura = 24.9
historial = [temperatura]  # últimas lecturas


def estado(temp):
    # Solo la regla: desde 25,0 °C es ALERTA
    return "ALERTA" if temp >= UMBRAL else "NORMAL"


def dibujar(temp):
    panel = np.full((ALTO, ANCHO, 3), (245, 240, 235), dtype=np.uint8)
    cv2.rectangle(panel, (0, 0), (ANCHO, 70), (64, 37, 11), -1)
    cv2.putText(panel, "SENATI - MONITOR CON ALERTAS", (20, 45),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(panel, "Zona: " + zona, (30, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (58, 38, 19), 2)

    # Temperatura grande (el ° se dibuja con un círculo)
    txt = f"{temp:.1f}".replace(".", ",")
    cv2.putText(panel, txt, (30, 220), cv2.FONT_HERSHEY_SIMPLEX, 2.5, (58, 38, 19), 5, cv2.LINE_AA)
    (w, h), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, 2.5, 5)
    cv2.circle(panel, (30 + w + 16, 220 - h + 10), 10, (58, 38, 19), 3, cv2.LINE_AA)
    cv2.putText(panel, "C", (30 + w + 32, 220), cv2.FONT_HERSHEY_SIMPLEX, 2.5, (58, 38, 19), 5, cv2.LINE_AA)

    # Recuadro de estado: verde NORMAL, rojo ALERTA
    color = (24, 35, 180) if estado(temp) == "ALERTA" else (71, 117, 10)
    cv2.rectangle(panel, (430, 140), (710, 220), color, -1)
    cv2.putText(panel, estado(temp), (460, 195), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (255, 255, 255), 3, cv2.LINE_AA)

    # Historial corto (últimas 5 lecturas)
    cv2.putText(panel, "Ultimas lecturas:", (30, 280), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (64, 37, 11), 2)
    for i, t in enumerate(reversed(historial[-5:])):
        c = (24, 35, 180) if estado(t) == "ALERTA" else (71, 117, 10)
        linea = f"{t:.1f} C  {estado(t)}".replace(".", ",")
        cv2.putText(panel, linea, (40, 310 + i * 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, c, 1, cv2.LINE_AA)

    cv2.putText(panel, "W: +0,1  S: -0,1  I: escribir  Q: salir", (30, 435),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (122, 101, 81), 1, cv2.LINE_AA)
    return panel


print("Teclas: W sube, S baja, I escribir temperatura, Q salir")
while True:
    cv2.imshow("Panel con alertas", dibujar(temperatura))
    tecla = cv2.waitKey(0) & 0xFF
    if tecla in (ord("q"), ord("Q")):
        break
    nueva = None
    if tecla in (ord("w"), ord("W")):
        nueva = round(temperatura + 0.1, 1)
    elif tecla in (ord("s"), ord("S")):
        nueva = round(temperatura - 0.1, 1)
    elif tecla in (ord("i"), ord("I")):
        texto = input("Temperatura en °C: ").replace(",", ".")
        try:
            nueva = float(texto)
        except ValueError:
            print("Valor no válido")
    if nueva is not None:
        temperatura = nueva
        historial.append(temperatura)
        print(f"{temperatura:.1f} °C -> {estado(temperatura)}")

cv2.destroyAllWindows()
