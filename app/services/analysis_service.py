"""Servicio de análisis exploratorio de datos."""

import math
import numpy as np
import pandas as pd
from app.services.data_service import get_dataset_summary, _safe_value


def analyze_column(df: pd.DataFrame, col: str) -> dict:
    """Genera estadísticas detalladas de una columna."""
    stats = {
        "columna": col,
        "tipo": str(df[col].dtype),
        "count": int(df[col].count()),
        "nulos": int(df[col].isnull().sum()),
        "unicos": int(df[col].nunique()),
    }

    if pd.api.types.is_numeric_dtype(df[col]):
        desc = df[col].describe()
        stats.update({
            "media": _safe_value(desc.get("mean")),
            "mediana": _safe_value(df[col].median()),
            "desviacion_std": _safe_value(desc.get("std")),
            "minimo": _safe_value(desc.get("min")),
            "maximo": _safe_value(desc.get("max")),
            "q1": _safe_value(desc.get("25%")),
            "q3": _safe_value(desc.get("75%")),
        })
    else:
        value_counts = df[col].value_counts()
        if len(value_counts) > 0:
            stats.update({
                "top_valor": str(value_counts.index[0]),
                "frecuencia_top": int(value_counts.iloc[0]),
            })

    return stats


def compute_correlations(df: pd.DataFrame, threshold: float = 0.5) -> list[dict]:
    """Calcula correlaciones significativas entre columnas numéricas."""
    num_df = df.select_dtypes(include=[np.number])
    if num_df.shape[1] < 2:
        return []

    corr_matrix = num_df.corr()
    correlaciones = []

    for i in range(len(corr_matrix.columns)):
        for j in range(i + 1, len(corr_matrix.columns)):
            col1 = corr_matrix.columns[i]
            col2 = corr_matrix.columns[j]
            val = corr_matrix.iloc[i, j]

            if math.isnan(val):
                continue

            abs_val = abs(val)
            if abs_val >= threshold:
                if abs_val >= 0.8:
                    interp = "Correlación muy fuerte"
                elif abs_val >= 0.6:
                    interp = "Correlación fuerte"
                else:
                    interp = "Correlación moderada"

                if val < 0:
                    interp += " (negativa/inversa)"
                else:
                    interp += " (positiva/directa)"

                correlaciones.append({
                    "columna_1": col1,
                    "columna_2": col2,
                    "correlacion": round(float(val), 4),
                    "interpretacion": interp,
                })

    correlaciones.sort(key=lambda x: abs(x["correlacion"]), reverse=True)
    return correlaciones


def quality_alerts(df: pd.DataFrame) -> list[str]:
    """Genera alertas de calidad de datos."""
    alertas = []
    total = len(df)

    # Alertas de nulos
    for col in df.columns:
        pct = df[col].isnull().sum() / total * 100
        if pct > 50:
            alertas.append(f"⚠️ CRÍTICO: '{col}' tiene {pct:.1f}% de valores nulos")
        elif pct > 20:
            alertas.append(f"⚡ ALERTA: '{col}' tiene {pct:.1f}% de valores nulos")

    # Alertas de duplicados
    dup_pct = df.duplicated().sum() / total * 100
    if dup_pct > 10:
        alertas.append(f"⚠️ {dup_pct:.1f}% de filas son duplicadas")

    # Alertas de cardinalidad
    for col in df.select_dtypes(include=["object"]).columns:
        if df[col].nunique() == total:
            alertas.append(f"📋 '{col}' tiene valores únicos en cada fila (posible ID)")
        elif df[col].nunique() == 1:
            alertas.append(f"📋 '{col}' tiene un solo valor único (columna constante)")

    # Alertas de distribución
    for col in df.select_dtypes(include=[np.number]).columns:
        skew = df[col].skew()
        if not math.isnan(skew) and abs(skew) > 2:
            direction = "derecha" if skew > 0 else "izquierda"
            alertas.append(
                f"📊 '{col}' tiene distribución muy sesgada hacia la {direction} (skew={skew:.2f})"
            )

    if not alertas:
        alertas.append("✅ No se detectaron problemas significativos de calidad")

    return alertas


def run_exploratory_analysis(df: pd.DataFrame) -> dict:
    """Ejecuta análisis exploratorio completo."""
    resumen = get_dataset_summary(df)
    stats_cols = [analyze_column(df, col) for col in df.columns]
    correlaciones = compute_correlations(df)
    alertas = quality_alerts(df)

    return {
        "resumen_general": resumen,
        "estadisticas_por_columna": stats_cols,
        "correlaciones_significativas": correlaciones,
        "alertas_calidad": alertas,
    }
