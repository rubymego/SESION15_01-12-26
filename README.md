# Monitor de temperatura del almacén

**SENATI · Seminario de Complementación Práctica II · HT-04**

Monitor en Python para las tres zonas del almacén: **Recepción**, **Almacenamiento** y **Despacho**.
Usa lecturas simuladas, un modelo de **TensorFlow Lite** para clasificar cada temperatura y un panel hecho con **OpenCV**.
Las lecturas también se ven en un tablero HTML.

Cada lectura se compara de dos formas:

| Criterio | NORMAL | ALERTA |
|---|---|---|
| Regla del almacén | menos de 25,0 °C | desde 25,0 °C |
| Modelo TFLite | puntaje < 0,5 | puntaje >= 0,5 |

Si la regla y el modelo no coinciden, se cuenta como **discrepancia** y se guarda en `datos/diferencias_regla_modelo.csv`.

## Resultados del modelo

- Exactitud de evaluación: **100 %**
- Tamaño de `modelo.tflite`: **1860 bytes**
- Las cinco lecturas de prueba coinciden con la regla (**5 de 5**):

| Temperatura | Esperado | Puntaje real | Mostrado |
|---|---|---|---|
| 23,0 °C | NORMAL | 1,817e-08 | NORMAL |
| 24,9 °C | NORMAL | 9,643e-06 | NORMAL |
| 25,0 °C | ALERTA | 0,999988 | ALERTA |
| 25,1 °C | ALERTA | 1,000000 | ALERTA |
| 25,3 °C | ALERTA | 1,000000 | ALERTA |

> El modelo aprendió su límite cerca de 24,95 °C. Con lecturas de un decimal coincide siempre con la regla,
> pero un valor como 24,97 °C daría ALERTA en el modelo y NORMAL en la regla (discrepancia).

## Requisitos

- Windows con Python 3.12
- Librerías: `opencv-python`, `numpy`, `pandas`, `tensorflow` (versiones en `requirements.txt`)

## Descargar o clonar el proyecto

Con Git:

```powershell
git clone https://github.com/rubymego/SESION15_01-12-26.git
cd SESION15_01-12-26
```

Sin Git: en la página del repositorio entra a **Code → Download ZIP**, descomprime el archivo y abre la carpeta.

> La carpeta `.venv` no se sube al repositorio (está en `.gitignore`), así que hay que crearla con los pasos de Instalación.
> El archivo `modelo.tflite` sí viene incluido, por eso el panel se puede abrir sin volver a entrenar.

## Instalación

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import cv2, numpy, pandas, tensorflow; print('Entorno listo')"
```

## Cómo ejecutar (paso a paso)

Todo se ejecuta desde la carpeta del proyecto con `.\.venv\Scripts\python.exe`:

1. **Entrenar el modelo** (solo la primera vez):
   `.\.venv\Scripts\python.exe entrenar.py` → crea `modelo.tflite` y `modelo.keras`.
2. **Probar las cinco lecturas**:
   `.\.venv\Scripts\python.exe pruebas.py` → tabla en pantalla y `evidencias/pruebas_resultados.csv`.
3. **Pruebas automáticas**:
   `.\.venv\Scripts\python.exe -m unittest discover tests`
4. **Abrir el panel completo**:
   `.\.venv\Scripts\python.exe app.py` (o doble clic en `ejecutar.bat`).
5. **Lectura puntual por consola**:
   `.\.venv\Scripts\python.exe monitor.py Almacenamiento 24,9` (acepta coma o punto).
6. **Generar evidencias para el informe**:
   `.\.venv\Scripts\python.exe generar_evidencias.py`
7. **Menú con todas las opciones**:
   `.\.venv\Scripts\python.exe main.py` → 1 panel, 2 pruebas, 3 evidencias, 4 tablero HTML, 0 salir.
8. **Diseños previos del panel** (evidencia de la guía):
   `panel_basico.py` (primer diseño) y `panel_alertas.py` (segundo diseño, teclas W, S, I y Q).

## Teclas del panel

| Tecla | Acción |
|---|---|
| W / S | Sube o baja 0,1 °C en la zona seleccionada (pasa a modo manual) |
| 1 / 2 / 3 | Selecciona Recepción, Almacenamiento o Despacho |
| A | Vuelve al modo automático (una lectura por zona cada 1,5 s) |
| T | Muestra las cinco pruebas del clasificador (T otra vez la oculta) |
| H | Abre el tablero HTML en el navegador |
| E | Exporta el historial a CSV |
| G | Guarda una captura del panel en `evidencias/` |
| Q o Esc | Cierra el panel y guarda todo |

Las teclas funcionan en mayúscula o minúscula. La ventana también se puede cerrar con la X.

## Qué muestra el panel

- Título, subtítulo y fecha y hora actualizadas.
- Tres tarjetas (una por zona): temperatura, estado NORMAL o ALERTA, círculo indicador, puntaje del modelo,
  "Regla | Modelo" y hora de la lectura. La zona seleccionada tiene borde dorado.
- **Controles del monitor**, **Alertas recientes** (las últimas 5) y **Estado del sistema**
  (lecturas, alertas, discrepancias, modo y umbral).

## Estructura del proyecto

```
SESION15_01_12_26/
├── app.py                  Punto de entrada: abre el panel completo
├── main.py                 Menú de consola
├── monitor.py              Panel de OpenCV y lectura puntual por consola
├── configuracion.py        Umbral, zonas, rutas, colores, ventana y abrir_tablero()
├── sensor_simulado.py      Lecturas simuladas entre 20 y 28 °C (caminata aleatoria)
├── modelo_temperatura.py   Carga modelo.tflite, predecir() y la regla de 25,0 °C
├── registro.py             Guarda lecturas, alertas, diferencias y datos_almacen.js
├── generar_evidencias.py   Imágenes del panel, reporte y carpeta entrega/
├── entrenar.py             Entrena el modelo (modelo.tflite y modelo.keras)
├── pruebas.py              Las cinco lecturas del PASO 5
├── panel_basico.py         Primer diseño del panel
├── panel_alertas.py        Segundo diseño del panel
├── ejecutar.bat            Abre el panel con el Python del .venv
├── modelo.tflite / modelo.keras
├── requirements.txt / .gitignore / README.md
├── datos/                  lecturas_almacen.csv, alertas_almacen.csv, diferencias_regla_modelo.csv
├── dashboard/              Monitor_Temperatura_Mejorado.html + datos_almacen.js
├── evidencias/             panel_normal.png, panel_alerta.png, panel_pruebas.png,
│                           tabla_pruebas.png, pruebas_resultados.csv y capturas
├── reportes/               reporte_pruebas.txt y RESULTADOS.txt
├── entrega/                Archivos para entregar (entrenar.py, monitor.py, modelo.tflite,
│                           lecturas_almacen.csv, tablero HTML y datos_almacen.js)
└── tests/                  test_clasificador.py
```

## Tablero HTML

- Se abre con la tecla **H**, con la opción 4 de `main.py` o con doble clic en `dashboard/Monitor_Temperatura_Mejorado.html`.
- Lee `dashboard/datos_almacen.js`, que el monitor actualiza en cada lectura. Las lecturas de Python aparecen con la etiqueta **Python**
  y las columnas "Modelo" y "Regla vs modelo".
- Muestra las **últimas 500 lecturas** para que no se vuelva lento; el historial completo está en `datos/lecturas_almacen.csv`.
- Si el tablero ya estaba abierto, recarga la página (F5) para ver las lecturas nuevas.

## Notas

- Los CSV usan `;` como separador, coma decimal y BOM, para que se abran bien en Excel.
- El historial se va sumando entre ejecuciones. Para empezar de cero, borra los archivos de `datos/`.
- Si falta `modelo.tflite`, ejecuta primero `entrenar.py`.
