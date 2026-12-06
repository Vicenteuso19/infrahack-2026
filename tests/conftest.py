"""Aísla los datos de las pruebas: nunca tocan data/proyectos ni data/orquestador.sqlite."""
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
    from proyecto import cartera, motor, titular
    monkeypatch.setattr(cartera, "CARPETA", tmp_path / "proyectos")
    monkeypatch.setattr(motor, "BD", tmp_path / "orquestador.sqlite")
    monkeypatch.setattr(titular, "llm_configurado", lambda: False)
    monkeypatch.setattr("proyecto.extraccion.llm_configurado", lambda: False)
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
