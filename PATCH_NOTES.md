# Patch Notes — Mejoras y correcciones (tecnojob)

Resumen sencillo de los cambios aplicados para corregir pequeños fallos detectados al probar el proyecto. Todos los cambios son cortos y mantienen el código fácil de leer.

---

## 1. Reconocimiento de "Castilla y León" (`limpieza.py`)
* **Qué pasaba antes:** Al separar ubicaciones por `" y "` (pensado para ofertas tipo *"Madrid y Barcelona"*), el texto `"Castilla y León"` se partía en `"Castilla"` y `"León"`, así que nunca coincidía con esa comunidad autónoma.
* **Qué cambia:** Al comprobar la comunidad autónoma en `coincidencia_ubicacion()`, también se revisa el texto sin cortar por `" y "`.

## 2. Salarios en formato `25k - 30k` en Ticjob (`scrapers/ticjob.py`)
* **Qué pasaba antes:** En `getSalario()`, si el salario venía como `"25k - 30k"`, solo se multiplicaba el mínimo por `1000` (`25000`), pero el máximo se quedaba en `30`, estropeando la media.
* **Qué cambia:** Ahora también se multiplica `maximo` por `1000` cuando es menor de `1000`.

## 3. Dos precios de Numbeo actualizados (`scrapers/numbeo_ciudades.py`)
* **Qué pasaba antes:** Numbeo cambió ligeramente el texto en inglés de dos filas de su tabla, por lo que `menu_restaurante` y `abono_transporte` salían vacíos al actualizar datos.
* **Qué cambia:** Se actualizan los dos nombres en el diccionario `conceptos`:
  * `'Meal, Inexpensive Restaurant'` → `'Meal at an Inexpensive Restaurant'`
  * `'Monthly Pass (Regular Price)'` → `'Monthly Public Transport Pass (Regular Price)'`

## 4. Limpieza de espacios, seguridad con varios clientes y tabla vacía (`consulta.py`)
* **Espacio al final en nombres bilingües (`nombreBonito`):** Se añade `.strip()` para que `"Donostia / San Sebastián"` quede como `"Donostia"` sin espacio sobrante al final.
* **Protección al guardar CSVs (`_CANDADO_CSV`):** Como el servidor atiende cada cliente en un hilo, se añade un `threading.Lock()` al actualizar `ticjob.csv` y `tecnoempleo.csv` para evitar que dos consultas a la vez pisen el mismo archivo.
* **Ranking vacío (`compararCiudades`):** Si alguna vez no hubiera ciudades para comparar, devuelve una tabla vacía con las columnas esperadas en lugar de lanzar un error.

## 5. Control de errores en el botón "Actualizar ahora" (`main.py`)
* **Qué pasaba antes:** Si el servidor no respondía al pulsar *"Actualizar ahora"*, Streamlit mostraba un error técnico de Python (traceback) en vez de un mensaje amigable.
* **Qué cambia:** Se añade `try / except OSError` igual que en el botón *"Buscar"* y se muestra `st.error(...)`.

## 6. Dependencias más flexibles (`requirements.txt`)
* **Qué pasaba antes:** Las versiones exactas con `==` (por ejemplo `pandas==3.0.0`) podían hacer fallar `pip install -r requirements.txt` en ordenadores con otra versión de Python.
* **Qué cambia:** Se cambian por versiones mínimas (`>=`) compatibles con Python 3.10 en adelante.
