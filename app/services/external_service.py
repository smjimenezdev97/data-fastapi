"""Servicio para integración con APIs externas."""

import httpx
from fastapi import HTTPException


BASE_COUNTRIES = "https://restcountries.com/v3.1"
BASE_JSONPLACEHOLDER = "https://jsonplaceholder.typicode.com"


async def fetch_country(name: str) -> dict:
    """Obtiene información de un país desde RestCountries API."""
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(f"{BASE_COUNTRIES}/name/{name}")

    if response.status_code != 200:
        raise HTTPException(status_code=404, detail=f"País '{name}' no encontrado")

    data = response.json()[0]
    return {
        "nombre": data.get("name", {}).get("common", "N/A"),
        "capital": data.get("capital", ["N/A"])[0] if data.get("capital") else None,
        "region": data.get("region", "N/A"),
        "poblacion": data.get("population", 0),
        "area": data.get("area"),
        "idiomas": list(data.get("languages", {}).values()),
        "monedas": [v["name"] for v in data.get("currencies", {}).values()],
    }


async def fetch_countries_by_region(region: str) -> list[dict]:
    """Obtiene países de una región para análisis agregado."""
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(f"{BASE_COUNTRIES}/region/{region}")

    if response.status_code != 200:
        raise HTTPException(status_code=404, detail=f"Región '{region}' no encontrada")

    countries = response.json()
    return [
        {
            "nombre": c.get("name", {}).get("common", "N/A"),
            "poblacion": c.get("population", 0),
            "area": c.get("area", 0),
            "densidad": (
                round(c.get("population", 0) / c["area"], 2)
                if c.get("area") and c["area"] > 0
                else None
            ),
        }
        for c in countries
    ]


async def fetch_jsonplaceholder_data(resource: str, limit: int = 10) -> list[dict]:
    """Obtiene datos de JSONPlaceholder para demostrar procesamiento."""
    valid = ["posts", "comments", "users", "todos", "albums", "photos"]
    if resource not in valid:
        raise HTTPException(
            status_code=400,
            detail=f"Recurso inválido. Opciones: {valid}",
        )

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(f"{BASE_JSONPLACEHOLDER}/{resource}")

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Error al conectar con API externa")

    data = response.json()
    return data[:limit]
