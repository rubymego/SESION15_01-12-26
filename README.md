vscode_lsp_terminal_prompt_tracker= {}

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

0. **Crear los CSV de entrada** (solo si faltan en `datos/`):
   `.\.venv\Scripts\python.exe generar_datos.py`
1. **Entrenar el modelo** (solo la primera vez):
   `.\.venv\Scripts\python.exe entrenar.py` → lee `datos/entrenamiento_temperaturas.csv` y crea `modelo.tflite` y `modelo.keras`.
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
9. **Imágenes térmicas de prueba** para el tablero:
   `.\.venv\Scripts\python.exe crear_imagenes_prueba.py` → crea `imagenes/` y muestra la temperatura que estimará la web.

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
├── generar_datos.py        Crea los CSV de entrada en datos/
├── entrenar.py             Entrena el modelo con el CSV (modelo.tflite y modelo.keras)
├── pruebas.py              Las cinco lecturas del PASO 5
├── panel_basico.py         Primer diseño del panel
├── panel_alertas.py        Segundo diseño del panel
├── crear_imagenes_prueba.py  Imágenes térmicas simuladas para el diagnóstico por imagen
├── ejecutar.bat            Abre el panel con el Python del .venv
├── modelo.tflite / modelo.keras
├── requirements.txt / .gitignore / README.md
├── datos/                  Entrada: entrenamiento_temperaturas.csv, pruebas_entrada.csv,
│                           lecturas_simuladas_almacen.csv
│                           Salida: lecturas_almacen.csv, alertas_almacen.csv, diferencias_regla_modelo.csv
├── dashboard/              Monitor_Temperatura_Mejorado.html + datos_almacen.js
├── imagenes/               termica_normal.png, termica_limite.png, termica_alerta.png
├── evidencias/             panel_normal.png, panel_alerta.png, panel_pruebas.png,
│                           tabla_pruebas.png, pruebas_resultados.csv y capturas
├── reportes/               reporte_pruebas.txt y RESULTADOS.txt
├── entrega/                Archivos para entregar (entrenar.py, monitor.py, modelo.tflite,
│                           lecturas_almacen.csv, tablero HTML y datos_almacen.js)
└── tests/                  test_clasificador.py
```

## De dónde salen los datos

Los datos de entrada están en `datos/` como CSV (separados con `;`, encabezados en español) y se leen con pandas.
Si faltan, se crean con `generar_datos.py`. También se copian a `entrega/` al ejecutar `generar_evidencias.py`.

| CSV | Columnas | Lo usa |
|---|---|---|
| `entrenamiento_temperaturas.csv` | `temperatura;etiqueta;estado` (2000 filas, 10 a 40 °C, 1 = ALERTA desde 25,0 °C) | `entrenar.py` (80 % entrena, 20 % evalúa) |
| `pruebas_entrada.csv` | `temperatura;estado_esperado` (23,0; 24,9; 25,0; 25,1; 25,3) | `pruebas.py`, tecla **T** del panel, `tests/test_clasificador.py` y `generar_evidencias.py` |
| `lecturas_simuladas_almacen.csv` | `Fecha y hora;Zona;Temperatura (°C);Estado;Modelo;Regla vs modelo` (120 lecturas, 40 por zona) | `sensor_simulado.py` en el modo automático y botón **Cargar CSV** del tablero |

- `entrenamiento_temperaturas.csv` tiene los mismos 2000 datos que antes generaba `entrenar.py` (semilla 42), por eso el modelo sigue igual: 100 % y 1860 bytes.
- En modo automático el panel toma una lectura por zona en el orden del CSV y vuelve a empezar al terminar.
  Si falta el archivo, avisa en la terminal y usa lecturas aleatorias.
- Las salidas del monitor (`lecturas_almacen.csv`, `alertas_almacen.csv`, `diferencias_regla_modelo.csv`) también quedan en `datos/`.

## Tablero HTML

- Se abre con la tecla **H**, con la opción 4 de `main.py` o con doble clic en `dashboard/Monitor_Temperatura_Mejorado.html`.
- Lee `dashboard/datos_almacen.js`, que el monitor actualiza en cada lectura. Las lecturas de Python aparecen con la etiqueta **Python**
  y las columnas "Modelo" y "Regla vs modelo".
- Muestra las **últimas 500 lecturas** para que no se vuelva lento; el historial completo está en `datos/lecturas_almacen.csv`.
- Si el tablero ya estaba abierto, recarga la página (F5) para ver las lecturas nuevas.

## Diagnóstico por imagen en el tablero

1. Abre `dashboard/Monitor_Temperatura_Mejorado.html`.
2. En la tarjeta **Diagnóstico por imagen** elige la zona.
3. Presiona el botón dorado **Subir imagen** o arrastra la imagen al recuadro (PNG, JPG o JPEG, máximo 5 MB).
   Enseguida aparecen la vista previa y el nombre del archivo.
   Para probar usa las de `imagenes/`: `termica_normal.png` (≈ 23,5 °C), `termica_limite.png` (≈ 25,0 °C) y `termica_alerta.png` (≈ 27,5 °C).
4. Presiona **Diagnosticar**: aparece la temperatura estimada, el estado NORMAL o ALERTA y la barra respecto a 25,0 °C.
5. Presiona **Registrar lectura estimada**: la lectura pasa al historial con la etiqueta **Imagen** y se actualizan las tarjetas, el gráfico y las alertas.

> **Nota:** la temperatura se **estima por el color** de una imagen térmica simulada (tono azul = 15 °C, rojo = 35 °C,
> promedio del 5 % de píxeles más calientes). No es una medición real. En la página el estado se decide con la regla
> de 25,0 °C; el modelo TensorFlow Lite solo corre en Python, por eso estas lecturas tienen "—" en Modelo y Regla vs modelo.

## Cargar CSV

1. En **Historial de lecturas** presiona **Cargar CSV** y elige un archivo, por ejemplo `datos/lecturas_simuladas_almacen.csv` (120 lecturas).
2. El archivo debe usar `;` y tener las columnas `Fecha y hora;Zona;Temperatura (°C)` (también sirven `Estado;Modelo;Regla vs modelo`,
   que es el mismo formato de "Descargar CSV"). La temperatura puede llevar coma o punto.
3. Se descartan las filas con zona desconocida, temperatura fuera de -50 a 100 °C, fecha inválida o que ya estaban cargadas.
   Un mensaje indica cuántas filas se cargaron y cuántas se descartaron. Las filas cargadas llevan la etiqueta **CSV**
   y su estado se vuelve a calcular con la regla de 25,0 °C.

## Notas

- Los CSV usan `;` como separador, coma decimal y BOM, para que se abran bien en Excel.
- El historial se va sumando entre ejecuciones. Para empezar de cero, borra los archivos de `datos/`.
- Si falta `modelo.tflite`, ejecuta primero `entrenar.py`.
