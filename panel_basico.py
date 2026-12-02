# panel_basico.py - PRIMER DISEÑO del panel (solo título y temperatura)
# SENATI - Seminario de Complementación Práctica II
import cv2
import numpy as np

# Cómo se reciben la zona y la temperatura:
# en este primer diseño son datos fijos (lectura simulada).
zona = "Almacenamiento"
temperatura = 24.9

# Cómo se prepara la imagen:
# es una matriz de NumPy de 400 de alto x 700 de ancho con 3 canales (BGR).
# np.full la llena con un color de fondo gris claro.
ALTO, ANCHO = 400, 700
panel = np.full((ALTO, ANCHO, 3), (245, 240, 235), dtype=np.uint8)

# Franja azul marino arriba para el título
cv2.rectangle(panel, (0, 0), (ANCHO, 70), (64, 37, 11), -1)

# Cómo se colocan los textos con cv2.putText:
# putText(imagen, texto, (x, y) esquina inferior izquierda, fuente, tamaño, color BGR, grosor)
cv2.putText(panel, "SENATI - MONITOR DE TEMPERATURA", (20, 45),
            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
cv2.putText(panel, "Zona: " + zona, (40, 140),
            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (58, 38, 19), 2, cv2.LINE_AA)

# La temperatura se escribe grande. La fuente de OpenCV no tiene el símbolo °,
# por eso se dibuja con un círculo pequeño antes de la "C".
texto_temp = f"{temperatura:.1f}".replace(".", ",")
cv2.putText(panel, texto_temp, (40, 270), cv2.FONT_HERSHEY_SIMPLEX, 3, (58, 38, 19), 6, cv2.LINE_AA)
(ancho_txt, alto_txt), _ = cv2.getTextSize(texto_temp, cv2.FONT_HERSHEY_SIMPLEX, 3, 6)
cv2.circle(panel, (40 + ancho_txt + 20, 270 - alto_txt + 12), 12, (58, 38, 19), 4, cv2.LINE_AA)
cv2.putText(panel, "C", (40 + ancho_txt + 40, 270), cv2.FONT_HERSHEY_SIMPLEX, 3, (58, 38, 19), 6, cv2.LINE_AA)

cv2.putText(panel, "Presiona cualquier tecla para cerrar", (40, 370),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (122, 101, 81), 1, cv2.LINE_AA)

# Cómo se cierra la ventana:
# cv2.imshow la muestra, cv2.waitKey(0) espera una tecla y destroyAllWindows la cierra.
cv2.imshow("Panel basico", panel)
cv2.waitKey(0)
cv2.destroyAllWindows()
