# 🚀 DataFlow API — Plataforma de Tratamiento y Análisis de Datos

API construida con **FastAPI** que demuestra tratamiento profesional de datos con integración de APIs externas, procesamiento de datasets y pipelines ETL automatizados.

## 📦 Estructura del Proyecto

```
data-api/
├── app/
│   ├── main.py                  # Aplicación FastAPI principal
│   ├── routers/
│   │   ├── external_api.py      # Integración con APIs externas
│   │   ├── data_processing.py   # Procesamiento de datos CSV
│   │   ├── etl_pipeline.py      # Pipeline ETL automatizado
│   │   └── analysis.py          # Análisis exploratorio
│   ├── services/
│   │   ├── external_service.py  # Lógica de conexión a APIs
│   │   ├── data_service.py      # Lógica de procesamiento
│   │   ├── etl_service.py       # Lógica del pipeline ETL
│   │   └── analysis_service.py  # Lógica de análisis estadístico
│   └── models/
│       └── schemas.py           # Modelos Pydantic
├── tests/
│   └── test_api.py              # Tests con pytest
├── data/
│   └── sample_employees.csv     # Dataset de ejemplo
├── requirements.txt
└── README.md
```

## 🛠️ Instalación y Ejecución

### 1. Clonar/Descargar el proyecto

### 2. Crear entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate       # macOS/Linux
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Ejecutar la API

```bash
uvicorn app.main:app --reload --port 8000
```

### 5. Abrir documentación interactiva

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Ejecutar Tests

```bash
pytest tests/ -v
```

## 📋 Módulos y Endpoints

### 🌐 APIs Externas — Integración con servicios externos

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/external/country/{name}` | Info detallada de un país |
| GET | `/external/country/compare/{c1}/{c2}` | Compara dos países |
| GET | `/external/region/{region}/stats` | Estadísticas de una región |
| GET | `/external/jsonplaceholder/{resource}` | Datos de JSONPlaceholder |

**Ejemplo:**
```bash
curl http://localhost:8000/external/country/Mexico
curl http://localhost:8000/external/region/Americas/stats
```

### 🔧 Procesamiento de Datos — Carga y transformación de CSV

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/processing/upload/summary` | Resumen del dataset |
| POST | `/processing/upload/preview` | Vista previa de los datos |
| POST | `/processing/upload/clean` | Limpieza automática |
| POST | `/processing/upload/transform` | Transformar una columna |

**Ejemplo:**
```bash
curl -X POST http://localhost:8000/processing/upload/summary \
  -F "file=@data/sample_employees.csv"
```

### ⚙️ Pipeline ETL — Extract, Transform, Load

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/etl/run` | Ejecuta ETL (solo resumen) |
| POST | `/etl/run/full` | ETL completo con datos |

**Ejemplo:**
```bash
curl -X POST "http://localhost:8000/etl/run?eliminar_duplicados=true&rellenar_nulos=true&metodo_relleno=media" \
  -F "file=@data/sample_employees.csv"
```

### 📊 Análisis Exploratorio

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/analysis/exploratory` | EDA completo |
| POST | `/analysis/column/{name}` | Estadísticas de una columna |
| POST | `/analysis/correlations` | Matriz de correlaciones |
| POST | `/analysis/quality` | Alertas de calidad |

**Ejemplo:**
```bash
curl -X POST http://localhost:8000/analysis/exploratory \
  -F "file=@data/sample_employees.csv"
```

## ✨ Puntos Extra Implementados

### 1. Integración con APIs Externas
- **RestCountries API**: Consulta, comparación y análisis estadístico por regiones
- **JSONPlaceholder**: Fuente de datos externa para demostración

### 2. Procesamiento de Datos
- Carga y validación de CSV
- Limpieza automática (duplicados, nulos, espacios)
- Transformaciones: normalización, estandarización, logarítmica, categorización

### 3. Demo de Solución Tecnológica: Pipeline ETL
- **Extract**: Análisis automático de estructura
- **Transform**: Limpieza configurable, detección de outliers, normalización
- **Load**: Resumen estadístico completo del resultado

### 4. Análisis Exploratorio Automatizado
- Estadísticas descriptivas por columna
- Detección de correlaciones significativas con interpretación
- Alertas de calidad de datos (nulos, duplicados, sesgos, cardinalidad)

## 🏗️ Tecnologías

- **FastAPI** — Framework web async
- **Pandas / NumPy** — Procesamiento de datos
- **Pydantic** — Validación de modelos
- **HTTPX** — Cliente HTTP async para APIs externas
- **Pytest** — Testing

---

## 📸 Capturas de Pantalla — Demostración de Endpoints

### GET `/` — Health Check y bienvenida

Endpoint raíz que confirma que la API está en línea y muestra los módulos disponibles.

![Health Check](screenshots/getbase.png)

---

### GET `/external/country/Mexico` — Información de un país

Consulta a la API externa RestCountries para obtener datos detallados de México: capital, región, población, idiomas y moneda.

![Info de país](screenshots/external.png)

---

### GET `/external/country/compare/Mexico/Colombia` — Comparación entre países

Compara dos países mostrando sus datos lado a lado, la diferencia de población y cuál es el más poblado.

![Comparación de países](screenshots/comparacion.png)

---

### GET `/external/region/africa/stats` — Estadísticas de una región

Análisis agregado de todos los países de África: población total, promedio, área, densidad y el top 5 de países más poblados.

![Estadísticas de región](screenshots/estadisticas.png)

---

### GET `/external/jsonplaceholder/comments` — Datos de API externa

Obtiene datos de JSONPlaceholder (comments) para demostrar la integración con fuentes de datos externas.

![Datos externos](screenshots/dataexterna.png)

---

### POST `/processing/upload/summary` — Resumen del dataset

Sube el archivo CSV y retorna un resumen completo: cantidad de filas, columnas, tipos de datos, valores nulos y su porcentaje.

```bash
curl -X POST http://localhost:8000/processing/upload/summary \
  -F "file=@data/sample_employees.csv"
```

![Resumen del dataset](screenshots/resumen.png)

---

### POST `/processing/upload/preview?filas=5` — Vista previa del dataset

Muestra las primeras 5 filas del CSV cargado para una inspección rápida de los datos.

```bash
curl -X POST "http://localhost:8000/processing/upload/preview?filas=5" \
  -F "file=@data/sample_employees.csv"
```

![Vista previa](screenshots/vistaprevia.png)

---

### POST `/processing/upload/clean` — Limpieza automática

Aplica limpieza automática al dataset: elimina duplicados, limpia espacios en blanco y rellena valores nulos (media para numéricos, moda para categóricos).

```bash
curl -X POST http://localhost:8000/processing/upload/clean \
  -F "file=@data/sample_employees.csv"
```

![Limpieza automática](screenshots/limpieza.png)

---

### POST `/processing/upload/transform` — Transformación de columna

Normaliza la columna `salario` al rango [0, 1], creando una nueva columna `salario_normalized`.

```bash
curl -X POST "http://localhost:8000/processing/upload/transform?columna=salario&operacion=normalize" \
  -F "file=@data/sample_employees.csv"
```

![Transformación](screenshots/transformar.png)

---

### POST `/etl/run` — Pipeline ETL (resumen)

Ejecuta el pipeline completo de Extract → Transform → Load con eliminación de duplicados, relleno de nulos por media y detección de outliers.

```bash
curl -X POST "http://localhost:8000/etl/run?eliminar_duplicados=true&rellenar_nulos=true&metodo_relleno=media&eliminar_outliers=true" \
  -F "file=@data/sample_employees.csv"
```

![Pipeline ETL](screenshots/pipeline.png)

---

### POST `/etl/run/full` — ETL completo con datos transformados

Ejecuta el pipeline ETL y además retorna los datos ya transformados, incluyendo columnas normalizadas de salario y edad.

```bash
curl -X POST "http://localhost:8000/etl/run/full?normalizar_columnas=salario,edad&preview_filas=10" \
  -F "file=@data/sample_employees.csv"
```

![ETL completo](screenshots/etl.png)

---

### POST `/analysis/exploratory` — Análisis exploratorio completo (EDA)

Genera un análisis exploratorio automatizado: resumen general, estadísticas descriptivas por columna, correlaciones significativas y alertas de calidad.

```bash
curl -X POST http://localhost:8000/analysis/exploratory \
  -F "file=@data/sample_employees.csv"
```

![Análisis exploratorio](screenshots/completo.png)

---

### POST `/analysis/correlations` — Matriz de correlaciones

Calcula las correlaciones entre todas las columnas numéricas y retorna solo las que superan el umbral indicado, con una interpretación en texto.

```bash
curl -X POST "http://localhost:8000/analysis/correlations?threshold=0.3" \
  -F "file=@data/sample_employees.csv"
```

![Correlaciones](screenshots/correlaciones.png)

---

### POST `/analysis/quality` — Alertas de calidad de datos

Analiza el dataset y genera alertas sobre problemas de calidad: columnas con muchos nulos, duplicados, columnas constantes y distribuciones sesgadas.

```bash
curl -X POST http://localhost:8000/analysis/quality \
  -F "file=@data/sample_employees.csv"
```

![Alertas de calidad](screenshots/alertas.png)