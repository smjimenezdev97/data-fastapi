"""Router para integración con APIs externas."""

from fastapi import APIRouter, Query
from app.services.external_service import (
    fetch_country,
    fetch_countries_by_region,
    fetch_jsonplaceholder_data,
)
from app.models.schemas import CountryInfo, CountryComparison

router = APIRouter(prefix="/external", tags=["🌐 APIs Externas"])


@router.get("/country/{name}", response_model=CountryInfo)
async def get_country(name: str):
    """
    Obtiene información detallada de un país.

    Integración con RestCountries API.
    Ejemplo: /external/country/Mexico
    """
    return await fetch_country(name)


@router.get("/country/compare/{country1}/{country2}", response_model=CountryComparison)
async def compare_countries(country1: str, country2: str):
    """
    Compara dos países: población, área, idiomas, etc.

    Ejemplo: /external/country/compare/Mexico/Colombia
    """
    p1 = await fetch_country(country1)
    p2 = await fetch_country(country2)

    diff = abs(p1["poblacion"] - p2["poblacion"])
    mas_poblado = p1["nombre"] if p1["poblacion"] > p2["poblacion"] else p2["nombre"]

    return {
        "pais_1": p1,
        "pais_2": p2,
        "diferencia_poblacion": diff,
        "mas_poblado": mas_poblado,
    }


@router.get("/region/{region}/stats")
async def region_statistics(region: str):
    """
    Análisis estadístico de una región: población total, promedio, país más/menos poblado.

    Regiones válidas: Africa, Americas, Asia, Europe, Oceania.
    """
    countries = await fetch_countries_by_region(region)

    poblaciones = [c["poblacion"] for c in countries]
    areas = [c["area"] for c in countries if c["area"] and c["area"] > 0]

    sorted_by_pop = sorted(countries, key=lambda x: x["poblacion"], reverse=True)

    return {
        "region": region,
        "total_paises": len(countries),
        "poblacion_total": sum(poblaciones),
        "poblacion_promedio": round(sum(poblaciones) / len(poblaciones), 0),
        "area_total_km2": round(sum(areas), 2) if areas else None,
        "pais_mas_poblado": sorted_by_pop[0] if sorted_by_pop else None,
        "pais_menos_poblado": sorted_by_pop[-1] if sorted_by_pop else None,
        "top_5_poblacion": sorted_by_pop[:5],
    }


@router.get("/jsonplaceholder/{resource}")
async def get_external_data(
    resource: str,
    limit: int = Query(default=10, ge=1, le=100, description="Cantidad de registros"),
):
    """
    Obtiene datos de JSONPlaceholder para procesamiento.

    Recursos: posts, comments, users, todos, albums, photos.
    """
    data = await fetch_jsonplaceholder_data(resource, limit)
    return {
        "source": "jsonplaceholder.typicode.com",
        "resource": resource,
        "total_registros": len(data),
        "data": data,
    }
