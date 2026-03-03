"""Tests para DataFlow API."""

import io
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# ========== Tests de Health Check ==========

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["api"] == "DataFlow API"


# ========== Tests de Procesamiento de Datos ==========

def _make_csv(content: str):
    """Helper para crear un archivo CSV en memoria."""
    return {"file": ("test.csv", io.BytesIO(content.encode()), "text/csv")}


def test_upload_summary():
    csv = "nombre,edad,ciudad\nAna,25,CDMX\nLuis,30,GDL\nMaria,22,MTY\n"
    response = client.post("/processing/upload/summary", files=_make_csv(csv))
    assert response.status_code == 200
    data = response.json()
    assert data["filas"] == 3
    assert data["columnas"] == 3
    assert "nombre" in data["columnas_nombres"]


def test_upload_preview():
    csv = "a,b\n1,2\n3,4\n5,6\n7,8\n9,10\n"
    response = client.post("/processing/upload/preview?filas=3", files=_make_csv(csv))
    assert response.status_code == 200
    data = response.json()
    assert data["total_filas"] == 5
    assert data["mostrando"] == 3
    assert len(data["datos"]) == 3


def test_upload_clean():
    csv = "nombre,edad\nAna,25\nAna,25\nLuis,\nMaria,22\n"
    response = client.post("/processing/upload/clean", files=_make_csv(csv))
    assert response.status_code == 200
    data = response.json()
    assert data["duplicados_eliminados"] >= 1
    assert data["filas_originales"] == 4


def test_upload_transform_normalize():
    csv = "valor\n10\n20\n30\n40\n50\n"
    response = client.post(
        "/processing/upload/transform?columna=valor&operacion=normalize",
        files=_make_csv(csv),
    )
    assert response.status_code == 200
    data = response.json()
    assert "valor_normalized" in data["columnas"]


def test_upload_invalid_file():
    bad_file = {"file": ("test.txt", io.BytesIO(b"no es csv"), "text/plain")}
    response = client.post("/processing/upload/summary", files=bad_file)
    assert response.status_code == 400


# ========== Tests de Pipeline ETL ==========

def test_etl_run():
    csv = "x,y,z\n1,10,a\n2,20,b\n3,,c\n1,10,a\n4,40,d\n"
    response = client.post(
        "/etl/run?eliminar_duplicados=true&rellenar_nulos=true&metodo_relleno=media",
        files=_make_csv(csv),
    )
    assert response.status_code == 200
    data = response.json()
    assert "etapas_ejecutadas" in data
    assert data["filas_entrada"] == 5
    assert data["filas_salida"] <= 5


def test_etl_full():
    csv = "score,category\n85,A\n90,B\n75,A\n95,C\n"
    response = client.post(
        "/etl/run/full?preview_filas=5",
        files=_make_csv(csv),
    )
    assert response.status_code == 200
    data = response.json()
    assert "datos_transformados" in data


# ========== Tests de Análisis ==========

def test_exploratory_analysis():
    csv = "edad,salario,departamento\n25,30000,IT\n30,45000,HR\n35,55000,IT\n28,38000,Finance\n40,62000,HR\n"
    response = client.post("/analysis/exploratory", files=_make_csv(csv))
    assert response.status_code == 200
    data = response.json()
    assert "resumen_general" in data
    assert "estadisticas_por_columna" in data
    assert "correlaciones_significativas" in data
    assert "alertas_calidad" in data


def test_column_analysis():
    csv = "precio,cantidad\n100,5\n200,3\n150,8\n300,2\n"
    response = client.post("/analysis/column/precio", files=_make_csv(csv))
    assert response.status_code == 200
    data = response.json()
    assert data["columna"] == "precio"
    assert "media" in data


def test_correlations():
    csv = "x,y\n1,2\n2,4\n3,6\n4,8\n5,10\n"
    response = client.post("/analysis/correlations?threshold=0.5", files=_make_csv(csv))
    assert response.status_code == 200
    data = response.json()
    assert data["total_correlaciones"] >= 1
    assert data["correlaciones"][0]["correlacion"] >= 0.9


def test_quality_check():
    csv = "id,valor,constante\n1,10,X\n2,,X\n3,,X\n4,,X\n5,50,X\n"
    response = client.post("/analysis/quality", files=_make_csv(csv))
    assert response.status_code == 200
    data = response.json()
    assert data["total_alertas"] >= 1


# ========== Tests de APIs Externas (mock-friendly) ==========
# Nota: Estos tests dependen de conexión a internet.
# En producción usarías mocks con pytest-httpx.

def test_external_country_invalid():
    """Test que un país inexistente devuelve 404."""
    response = client.get("/external/country/PaisQueNoExiste12345")
    assert response.status_code == 404
