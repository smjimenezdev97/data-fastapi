"""Servicio de Pipeline ETL (Extract, Transform, Load)."""

import math
import numpy as np
import pandas as pd
from app.services.data_service import _safe_value


def run_etl_pipeline(df: pd.DataFrame, config: dict) -> tuple[pd.DataFrame, dict]:
    """
    Ejecuta un pipeline ETL completo sobre el DataFrame.

    Etapas:
    1. Extract — Analiza estructura original
    2. Transform — Limpieza, normalización, outliers
    3. Load — Genera resumen y datos procesados
    """
    etapas = []
    transformaciones = {}
    filas_entrada = len(df)

    # === EXTRACT ===
    etapas.append("extract: análisis de estructura")
    estructura_original = {
        "filas": len(df),
        "columnas": len(df.columns),
        "nulos_totales": int(df.isnull().sum().sum()),
        "tipos": {col: str(dtype) for col, dtype in df.dtypes.items()},
    }
    transformaciones["estructura_original"] = estructura_original

    # === TRANSFORM ===

    # 1. Eliminar duplicados
    if config.get("eliminar_duplicados", True):
        antes = len(df)
        df = df.drop_duplicates()
        eliminados = antes - len(df)
        etapas.append(f"transform: eliminados {eliminados} duplicados")
        transformaciones["duplicados_eliminados"] = eliminados

    # 2. Rellenar nulos
    if config.get("rellenar_nulos", True):
        metodo = config.get("metodo_relleno", "media")
        cols_rellenadas = {}

        for col in df.columns:
            nulos = int(df[col].isnull().sum())
            if nulos > 0:
                if pd.api.types.is_numeric_dtype(df[col]):
                    if metodo == "media":
                        valor = df[col].mean()
                    elif metodo == "mediana":
                        valor = df[col].median()
                    elif metodo == "cero":
                        valor = 0
                    else:  # moda
                        mode_vals = df[col].mode()
                        valor = mode_vals[0] if len(mode_vals) > 0 else 0
                    df[col] = df[col].fillna(valor)
                    cols_rellenadas[col] = {
                        "nulos_rellenados": nulos,
                        "metodo": metodo,
                        "valor_usado": _safe_value(valor),
                    }
                else:
                    mode_vals = df[col].mode()
                    valor = mode_vals[0] if len(mode_vals) > 0 else "desconocido"
                    df[col] = df[col].fillna(valor)
                    cols_rellenadas[col] = {
                        "nulos_rellenados": nulos,
                        "metodo": "moda",
                        "valor_usado": str(valor),
                    }

        etapas.append(f"transform: nulos rellenados en {len(cols_rellenadas)} columnas")
        transformaciones["nulos_rellenados"] = cols_rellenadas

    # 3. Eliminar outliers
    if config.get("eliminar_outliers", False):
        umbral = config.get("umbral_outliers", 3.0)
        num_cols = df.select_dtypes(include=[np.number]).columns
        antes = len(df)
        outliers_por_col = {}

        for col in num_cols:
            mean = df[col].mean()
            std = df[col].std()
            if std > 0:
                z_scores = ((df[col] - mean) / std).abs()
                outliers = int((z_scores > umbral).sum())
                outliers_por_col[col] = outliers
                df = df[z_scores <= umbral]

        eliminados = antes - len(df)
        etapas.append(f"transform: eliminados {eliminados} outliers (umbral={umbral}σ)")
        transformaciones["outliers"] = {
            "umbral_sigma": umbral,
            "filas_eliminadas": eliminados,
            "por_columna": outliers_por_col,
        }

    # 4. Normalizar columnas
    cols_normalizar = config.get("normalizar_columnas", [])
    if cols_normalizar:
        for col in cols_normalizar:
            if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                min_val = df[col].min()
                max_val = df[col].max()
                if max_val - min_val != 0:
                    df[f"{col}_norm"] = (df[col] - min_val) / (max_val - min_val)
                else:
                    df[f"{col}_norm"] = 0
        etapas.append(f"transform: normalizadas {len(cols_normalizar)} columnas")
        transformaciones["columnas_normalizadas"] = cols_normalizar

    # === LOAD ===
    etapas.append("load: generando resumen estadístico")

    # Resumen estadístico final
    num_cols = df.select_dtypes(include=[np.number]).columns
    resumen = {}
    for col in num_cols:
        resumen[col] = {
            "media": _safe_value(df[col].mean()),
            "mediana": _safe_value(df[col].median()),
            "std": _safe_value(df[col].std()),
            "min": _safe_value(df[col].min()),
            "max": _safe_value(df[col].max()),
        }

    resultado = {
        "etapas_ejecutadas": etapas,
        "filas_entrada": filas_entrada,
        "filas_salida": len(df),
        "transformaciones_aplicadas": transformaciones,
        "resumen_estadistico": resumen,
    }

    return df, resultado
