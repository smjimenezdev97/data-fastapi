"""Modelos Pydantic para validación de datos."""

from pydantic import BaseModel, Field
from typing import Optional


# --- Modelos para APIs Externas ---

class CountryInfo(BaseModel):
    nombre: str
    capital: Optional[str] = None
    region: str
    poblacion: int
    area: Optional[float] = None
    idiomas: list[str]
    monedas: list[str]

class CountryComparison(BaseModel):
    pais_1: CountryInfo
    pais_2: CountryInfo
    diferencia_poblacion: int
    mas_poblado: str


# --- Modelos para Procesamiento ---

class DatasetSummary(BaseModel):
    filas: int
    columnas: int
    columnas_nombres: list[str]
    tipos_datos: dict[str, str]
    valores_nulos: dict[str, int]
    porcentaje_nulos: dict[str, float]

class CleaningResult(BaseModel):
    filas_originales: int
    filas_despues_limpieza: int
    filas_eliminadas: int
    columnas_con_nulos_rellenados: list[str]
    duplicados_eliminados: int

class TransformationRequest(BaseModel):
    columna: str = Field(..., description="Nombre de la columna a transformar")
    operacion: str = Field(
        ...,
        description="Operación: 'normalize', 'standardize', 'log', 'categorize', 'uppercase', 'lowercase'"
    )
    bins: Optional[int] = Field(None, description="Número de bins para 'categorize'")


# --- Modelos para ETL ---

class ETLConfig(BaseModel):
    eliminar_duplicados: bool = True
    rellenar_nulos: bool = True
    metodo_relleno: str = Field(
        default="media",
        description="Método para rellenar nulos: 'media', 'mediana', 'moda', 'cero'"
    )
    normalizar_columnas: list[str] = Field(
        default=[],
        description="Columnas numéricas a normalizar (0-1)"
    )
    eliminar_outliers: bool = False
    umbral_outliers: float = Field(
        default=3.0,
        description="Umbral de desviaciones estándar para detectar outliers"
    )

class ETLResult(BaseModel):
    etapas_ejecutadas: list[str]
    filas_entrada: int
    filas_salida: int
    transformaciones_aplicadas: dict
    resumen_estadistico: dict


# --- Modelos para Análisis ---

class ColumnStats(BaseModel):
    columna: str
    tipo: str
    count: int
    nulos: int
    unicos: int
    # Numéricos
    media: Optional[float] = None
    mediana: Optional[float] = None
    desviacion_std: Optional[float] = None
    minimo: Optional[float] = None
    maximo: Optional[float] = None
    q1: Optional[float] = None
    q3: Optional[float] = None
    # Categóricos
    top_valor: Optional[str] = None
    frecuencia_top: Optional[int] = None

class CorrelationResult(BaseModel):
    columna_1: str
    columna_2: str
    correlacion: float
    interpretacion: str

class ExploratoryAnalysis(BaseModel):
    resumen_general: DatasetSummary
    estadisticas_por_columna: list[ColumnStats]
    correlaciones_significativas: list[CorrelationResult]
    alertas_calidad: list[str]
