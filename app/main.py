"""
DataFlow API - Plataforma de Tratamiento y Análisis de Datos
=============================================================
API construida con FastAPI que ofrece:
- Integración con APIs externas (RestCountries, JSONPlaceholder)
- Procesamiento y limpieza de datos (CSV upload + transformaciones)
- Pipeline ETL automatizado con análisis exploratorio
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import external_api, data_processing, etl_pipeline, analysis

app = FastAPI(
    title="DataFlow API",
    description=(
        "🚀 Plataforma de Tratamiento y Análisis de Datos.\n\n"
        "## Módulos\n\n"
        "- **🌐 APIs Externas** — Integración con RestCountries y JSONPlaceholder\n"
        "- **🔧 Procesamiento** — Carga, limpieza y transformación de datasets CSV\n"
        "- **⚙️ Pipeline ETL** — Extract, Transform, Load automatizado\n"
        "- **📊 Análisis** — Estadísticas descriptivas y análisis exploratorio\n"
    ),
    version="1.0.0",
    contact={
        "name": "DataFlow API",
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(external_api.router)
app.include_router(data_processing.router)
app.include_router(etl_pipeline.router)
app.include_router(analysis.router)


@app.get("/", tags=["Health"])
def root():
    """Health check y bienvenida a la API."""
    return {
        "status": "online",
        "api": "DataFlow API",
        "version": "1.0.0",
        "docs": "/docs",
        "modulos": [
            "GET /external  — Integración con APIs externas",
            "POST /processing — Procesamiento de datos CSV",
            "POST /etl — Pipeline ETL automatizado",
            "POST /analysis — Análisis exploratorio",
        ],
    }
