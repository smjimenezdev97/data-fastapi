"""Router para Pipeline ETL."""

from fastapi import APIRouter, UploadFile, File
from app.services.data_service import read_csv_upload, dataframe_to_records
from app.services.etl_service import run_etl_pipeline
from app.models.schemas import ETLConfig, ETLResult

router = APIRouter(prefix="/etl", tags=["⚙️ Pipeline ETL"])


@router.post("/run", response_model=ETLResult)
async def execute_etl(
    file: UploadFile = File(..., description="Archivo CSV de entrada"),
    eliminar_duplicados: bool = True,
    rellenar_nulos: bool = True,
    metodo_relleno: str = "media",
    normalizar_columnas: str = "",
    eliminar_outliers: bool = False,
    umbral_outliers: float = 3.0,
):
    """
    Ejecuta un pipeline ETL completo sobre un dataset CSV.

    **Etapas:**
    1. **Extract** — Lee y analiza la estructura del CSV
    2. **Transform** — Limpieza, relleno de nulos, normalización, outliers
    3. **Load** — Genera resumen estadístico del resultado

    **Parámetros de configuración:**
    - `eliminar_duplicados`: Elimina filas duplicadas
    - `rellenar_nulos`: Rellena valores faltantes
    - `metodo_relleno`: media, mediana, moda, cero
    - `normalizar_columnas`: Columnas a normalizar (separadas por coma)
    - `eliminar_outliers`: Elimina outliers por Z-score
    - `umbral_outliers`: Desviaciones estándar para considerar outlier
    """
    df = await read_csv_upload(file)

    cols_normalizar = [c.strip() for c in normalizar_columnas.split(",") if c.strip()]

    config = {
        "eliminar_duplicados": eliminar_duplicados,
        "rellenar_nulos": rellenar_nulos,
        "metodo_relleno": metodo_relleno,
        "normalizar_columnas": cols_normalizar,
        "eliminar_outliers": eliminar_outliers,
        "umbral_outliers": umbral_outliers,
    }

    _, resultado = run_etl_pipeline(df, config)
    return resultado


@router.post("/run/full")
async def execute_etl_with_data(
    file: UploadFile = File(..., description="Archivo CSV de entrada"),
    eliminar_duplicados: bool = True,
    rellenar_nulos: bool = True,
    metodo_relleno: str = "media",
    normalizar_columnas: str = "",
    eliminar_outliers: bool = False,
    umbral_outliers: float = 3.0,
    preview_filas: int = 20,
):
    """
    Ejecuta pipeline ETL y devuelve tanto el resumen como los datos transformados.
    """
    df = await read_csv_upload(file)

    cols_normalizar = [c.strip() for c in normalizar_columnas.split(",") if c.strip()]

    config = {
        "eliminar_duplicados": eliminar_duplicados,
        "rellenar_nulos": rellenar_nulos,
        "metodo_relleno": metodo_relleno,
        "normalizar_columnas": cols_normalizar,
        "eliminar_outliers": eliminar_outliers,
        "umbral_outliers": umbral_outliers,
    }

    df_result, resultado = run_etl_pipeline(df, config)

    return {
        **resultado,
        "datos_transformados": dataframe_to_records(df_result, limit=preview_filas),
    }
