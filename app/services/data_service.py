"""Servicio de procesamiento y transformación de datos."""

import io
import math
import pandas as pd
import numpy as np
from fastapi import UploadFile, HTTPException


async def read_csv_upload(file: UploadFile) -> pd.DataFrame:
    """Lee un archivo CSV subido y lo convierte a DataFrame."""
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Solo se aceptan archivos .csv")

    content = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error leyendo CSV: {str(e)}")

    return df


def get_dataset_summary(df: pd.DataFrame) -> dict:
    """Genera un resumen completo del dataset."""
    return {
        "filas": len(df),
        "columnas": len(df.columns),
        "columnas_nombres": list(df.columns),
        "tipos_datos": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "valores_nulos": {col: int(v) for col, v in df.isnull().sum().items()},
        "porcentaje_nulos": {
            col: round(v / len(df) * 100, 2)
            for col, v in df.isnull().sum().items()
        },
    }


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Limpia el dataset: duplicados, nulos, espacios en blanco."""
    original_rows = len(df)

    # Eliminar duplicados
    df_clean = df.drop_duplicates()
    duplicados = original_rows - len(df_clean)

    # Limpiar espacios en strings
    str_cols = df_clean.select_dtypes(include=["object"]).columns
    for col in str_cols:
        df_clean[col] = df_clean[col].str.strip()

    # Rellenar nulos: numéricos con media, categóricos con moda
    cols_rellenadas = []
    for col in df_clean.columns:
        if df_clean[col].isnull().any():
            if df_clean[col].dtype in ["float64", "int64"]:
                df_clean[col] = df_clean[col].fillna(df_clean[col].mean())
            else:
                mode_val = df_clean[col].mode()
                if len(mode_val) > 0:
                    df_clean[col] = df_clean[col].fillna(mode_val[0])
            cols_rellenadas.append(col)

    result = {
        "filas_originales": original_rows,
        "filas_despues_limpieza": len(df_clean),
        "filas_eliminadas": original_rows - len(df_clean),
        "columnas_con_nulos_rellenados": cols_rellenadas,
        "duplicados_eliminados": duplicados,
    }

    return df_clean, result


def transform_column(df: pd.DataFrame, columna: str, operacion: str, bins: int = 5) -> pd.DataFrame:
    """Aplica una transformación a una columna del DataFrame."""
    if columna not in df.columns:
        raise HTTPException(status_code=400, detail=f"Columna '{columna}' no existe")

    df_result = df.copy()

    if operacion == "normalize":
        if not pd.api.types.is_numeric_dtype(df_result[columna]):
            raise HTTPException(status_code=400, detail=f"'{columna}' no es numérica")
        min_val = df_result[columna].min()
        max_val = df_result[columna].max()
        if max_val - min_val == 0:
            df_result[f"{columna}_normalized"] = 0
        else:
            df_result[f"{columna}_normalized"] = (df_result[columna] - min_val) / (max_val - min_val)

    elif operacion == "standardize":
        if not pd.api.types.is_numeric_dtype(df_result[columna]):
            raise HTTPException(status_code=400, detail=f"'{columna}' no es numérica")
        mean = df_result[columna].mean()
        std = df_result[columna].std()
        if std == 0:
            df_result[f"{columna}_standardized"] = 0
        else:
            df_result[f"{columna}_standardized"] = (df_result[columna] - mean) / std

    elif operacion == "log":
        if not pd.api.types.is_numeric_dtype(df_result[columna]):
            raise HTTPException(status_code=400, detail=f"'{columna}' no es numérica")
        df_result[f"{columna}_log"] = df_result[columna].apply(
            lambda x: math.log(x) if x > 0 else None
        )

    elif operacion == "categorize":
        if not pd.api.types.is_numeric_dtype(df_result[columna]):
            raise HTTPException(status_code=400, detail=f"'{columna}' no es numérica")
        df_result[f"{columna}_category"] = pd.cut(df_result[columna], bins=bins, labels=False)

    elif operacion == "uppercase":
        if not pd.api.types.is_object_dtype(df_result[columna]):
            raise HTTPException(status_code=400, detail=f"'{columna}' no es de texto")
        df_result[columna] = df_result[columna].str.upper()

    elif operacion == "lowercase":
        if not pd.api.types.is_object_dtype(df_result[columna]):
            raise HTTPException(status_code=400, detail=f"'{columna}' no es de texto")
        df_result[columna] = df_result[columna].str.lower()

    else:
        raise HTTPException(
            status_code=400,
            detail="Operación no válida. Usa: normalize, standardize, log, categorize, uppercase, lowercase",
        )

    return df_result


def _safe_value(val):
    """Convierte valores numpy/pandas a tipos Python nativos serializables."""
    if val is None:
        return None
    if isinstance(val, (np.integer,)):
        return int(val)
    if isinstance(val, (np.floating,)):
        f = float(val)
        if math.isnan(f) or math.isinf(f):
            return None
        return round(f, 4)
    if isinstance(val, (np.bool_,)):
        return bool(val)
    if isinstance(val, float):
        if math.isnan(val) or math.isinf(val):
            return None
        return round(val, 4)
    return val


def dataframe_to_records(df: pd.DataFrame, limit: int = 100) -> list[dict]:
    """Convierte DataFrame a lista de dicts seguros para JSON."""
    records = df.head(limit).to_dict(orient="records")
    safe_records = []
    for record in records:
        safe_record = {}
        for k, v in record.items():
            safe_record[k] = _safe_value(v)
        safe_records.append(safe_record)
    return safe_records
