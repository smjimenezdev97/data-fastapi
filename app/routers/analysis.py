"""Router para análisis exploratorio de datos."""

from fastapi import APIRouter, UploadFile, File, Query
from app.services.data_service import read_csv_upload
from app.services.analysis_service import (
    analyze_column,
    compute_correlations,
    quality_alerts,
    run_exploratory_analysis,
)

router = APIRouter(prefix="/analysis", tags=["📊 Análisis Exploratorio"])


@router.post("/exploratory")
async def full_exploratory_analysis(file: UploadFile = File(..., description="Archivo CSV")):
    """
    Ejecuta un análisis exploratorio completo (EDA) sobre el dataset:

    - Resumen general del dataset
    - Estadísticas descriptivas por columna
    - Correlaciones significativas
    - Alertas de calidad de datos
    """
    df = await read_csv_upload(file)
    return run_exploratory_analysis(df)


@router.post("/column/{column_name}")
async def analyze_single_column(
    column_name: str,
    file: UploadFile = File(..., description="Archivo CSV"),
):
    """
    Análisis detallado de una columna específica.
    """
    df = await read_csv_upload(file)
    if column_name not in df.columns:
        return {"error": f"Columna '{column_name}' no encontrada. Disponibles: {list(df.columns)}"}
    return analyze_column(df, column_name)


@router.post("/correlations")
async def get_correlations(
    file: UploadFile = File(..., description="Archivo CSV"),
    threshold: float = Query(default=0.5, ge=0.0, le=1.0, description="Umbral mínimo de correlación"),
):
    """
    Calcula correlaciones entre todas las columnas numéricas.

    Solo retorna correlaciones con valor absoluto >= threshold.
    """
    df = await read_csv_upload(file)
    correlaciones = compute_correlations(df, threshold)
    return {
        "umbral": threshold,
        "total_correlaciones": len(correlaciones),
        "correlaciones": correlaciones,
    }


@router.post("/quality")
async def data_quality_check(file: UploadFile = File(..., description="Archivo CSV")):
    """
    Revisa la calidad del dataset y genera alertas sobre:

    - Columnas con alto porcentaje de nulos
    - Duplicados excesivos
    - Columnas constantes o con cardinalidad sospechosa
    - Distribuciones muy sesgadas
    """
    df = await read_csv_upload(file)
    alertas = quality_alerts(df)
    return {
        "total_alertas": len(alertas),
        "alertas": alertas,
    }
