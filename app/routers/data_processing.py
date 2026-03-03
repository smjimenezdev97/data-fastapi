"""Router para procesamiento y transformación de datos."""

from fastapi import APIRouter, UploadFile, File, Body
from app.services.data_service import (
    read_csv_upload,
    get_dataset_summary,
    clean_dataset,
    transform_column,
    dataframe_to_records,
)
from app.models.schemas import DatasetSummary, CleaningResult, TransformationRequest

router = APIRouter(prefix="/processing", tags=["🔧 Procesamiento de Datos"])


@router.post("/upload/summary", response_model=DatasetSummary)
async def upload_and_summarize(file: UploadFile = File(..., description="Archivo CSV")):
    """
    Sube un archivo CSV y obtiene un resumen completo del dataset.

    Retorna: filas, columnas, tipos de datos, nulos, etc.
    """
    df = await read_csv_upload(file)
    return get_dataset_summary(df)


@router.post("/upload/preview")
async def upload_and_preview(
    file: UploadFile = File(..., description="Archivo CSV"),
    filas: int = 10,
):
    """
    Sube un CSV y muestra las primeras N filas.
    """
    df = await read_csv_upload(file)
    return {
        "total_filas": len(df),
        "mostrando": min(filas, len(df)),
        "datos": dataframe_to_records(df, limit=filas),
    }


@router.post("/upload/clean", response_model=CleaningResult)
async def upload_and_clean(file: UploadFile = File(..., description="Archivo CSV")):
    """
    Sube un CSV y aplica limpieza automática:
    - Eliminación de duplicados
    - Limpieza de espacios en blanco
    - Relleno de nulos (media para numéricos, moda para categóricos)
    """
    df = await read_csv_upload(file)
    _, result = clean_dataset(df)
    return result


@router.post("/upload/transform")
async def upload_and_transform(
    file: UploadFile = File(..., description="Archivo CSV"),
    columna: str = "",
    operacion: str = "",
    bins: int = 5,
):
    """
    Sube un CSV y aplica una transformación a una columna.

    Operaciones disponibles:
    - **normalize**: Escala valores a rango [0, 1]
    - **standardize**: Z-score (media=0, std=1)
    - **log**: Transformación logarítmica
    - **categorize**: Discretiza en N bins
    - **uppercase** / **lowercase**: Para columnas de texto
    """
    df = await read_csv_upload(file)
    df_transformed = transform_column(df, columna, operacion, bins)
    return {
        "columna_transformada": columna,
        "operacion": operacion,
        "filas": len(df_transformed),
        "columnas": list(df_transformed.columns),
        "preview": dataframe_to_records(df_transformed, limit=10),
    }
