"""Aísla los datos de las pruebas: nunca tocan data/proyectos ni data/orquestador.sqlite."""
import os
from pathlib import Path
import sys

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ))


@pytest.fixture(autouse=True)
def datos(tmp_path, monkeypatch):
    """Carpeta de proyectos y base del orquestador temporales, sin LLM ni claves.

    Es automática: ninguna prueba, escrita hoy o mañana, toca data/proyectos ni data/orquestador.sqlite.
    """
    from proyecto import cartera, especialistas, motor, titular
    # Ninguna prueba puede consultar ni gastar créditos reales de los proveedores.
    for clave in ("CROMA_API_KEY", "CROMA_KEY", "FIRECRAWL_API_KEY", "FIRECRAWL_KEY"):
        monkeypatch.setenv(clave, "")
    monkeypatch.setattr(cartera, "CARPETA", tmp_path / "proyectos")
    monkeypatch.setattr(motor, "BD", tmp_path / "orquestador.sqlite")
    monkeypatch.setattr(titular, "llm_configurado", lambda: False)
    monkeypatch.setattr(especialistas, "llm_configurado", lambda: False)
    monkeypatch.setattr("proyecto.extraccion.llm_configurado", lambda: False)
    # Ninguna prueba sale a internet por la búsqueda de direcciones; las que la necesitan la reemplazan.
    import requests

    def sin_red(*args, **kwargs):
        raise requests.ConnectionError("sin red en las pruebas")
    monkeypatch.setattr("proyecto.ubicacion.requests.get", sin_red)

    def sin_mapas(*args, **kwargs):
        raise OSError("sin red en las pruebas")
    if not os.getenv("TERRITORIO_EN_VIVO"):  # la prueba en vivo de las capas se corre aparte
        monkeypatch.setattr("proyecto.territorio._abrir", sin_mapas)
    motor._checkpointer.cache_clear()
    motor._app.cache_clear()
    yield tmp_path
    motor._checkpointer.cache_clear()
    motor._app.cache_clear()


@pytest.fixture
def api(datos):
    from fastapi.testclient import TestClient
    from api import main
    return TestClient(main.app)
