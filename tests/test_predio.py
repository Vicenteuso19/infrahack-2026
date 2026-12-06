"""Contraste del predio con el SII (Croma), sin red ni clave."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from croma_infra import CromaClient, CromaError  # noqa: E402
from proyecto import predio  # noqa: E402
from proyecto.ficha import FUENTE_ARQUITECTO, Ficha  # noqa: E402


@pytest.fixture(autouse=True)
def sin_clave(monkeypatch):
    monkeypatch.delenv("CROMA_API_KEY", raising=False)
    monkeypatch.delenv("CROMA_KEY", raising=False)
    # aunque el .env tenga clave, los tests nunca llaman a Croma (cada consulta cobra crédito)
    monkeypatch.setattr(predio, "croma_configurado", lambda: False)


def ficha_tangata(**extra) -> Ficha:
    f = Ficha()
    for clave, valor in {"direccion": "Claudio Arrau 6810", "comuna": "Pudahuel", "rol_sii": "1-1",
                         "viviendas": 352, "superficie_terreno_m2": 10067.0, **extra}.items():
        f.registrar(clave, valor, "SEA · RCA Tangata Manu 2025, p. 3")
    return f


def cliente_falso(propiedad: dict | None, status: int = 200) -> CromaClient:
    def transporte(path, payload, key, timeout):
        data = {"found": propiedad is not None, "checked_at": "2026-12-06T10:00:00Z", "served_from": "upstream"}
        if propiedad is not None:
            data["property"] = propiedad
        return status, {"X-Request-Id": "req-test"}, {"data": data}
    return CromaClient("clave-de-prueba", transport=transporte)


@pytest.mark.parametrize("rol, esperado", [
    ("1-1", "1-1"), ("14111-1-1", "1-1"), (" 18 - 01 ", "18-1"),
    ("1234", None), ("0-5", None), ("a-1", None), (None, None),
])
def test_rol_local(rol, esperado):
    assert predio.rol_local(rol) == esperado


def test_sin_clave_usa_la_consulta_real_guardada_de_tangata():
    ev = predio.consultar("Pudahuel", "14111-1-1")
    assert ev["modo"] == "respaldo" and ev["synthetic"] is False
    c = predio.contraste(ficha_tangata(), ev)
    filas = {f["clave"]: f for f in c["filas"]}
    assert filas["direccion"]["resultado"] == "coincide"  # "AV CLAUDIO ARRAU 6810"
    assert filas["superficie_terreno_m2"]["resultado"] == "sin_dato_sii"  # null en el SII: no es cero
    registro = {r["etiqueta"]: r["valor"] for r in c["registro"]}
    assert registro["Destino registrado"] == "TRANSPORTE Y TELEC."
    assert c["coordenadas"] == {"lat": -33.456261, "lon": -70.731904}


def test_sin_clave_y_otro_rol_es_demo_y_no_se_puede_llevar_a_la_ficha():
    f = ficha_tangata(comuna="Providencia", rol_sii="18-1")
    ev = predio.consultar("Providencia", "18-1")
    assert ev["modo"] == "demo" and ev["synthetic"] is True
    assert not any(x["usable"] for x in predio.contraste(f, ev)["filas"])
    with pytest.raises(ValueError):
        predio.usar(f, ev, "superficie_terreno_m2")


def test_faltan_comuna_o_rol():
    with pytest.raises(ValueError):
        predio.consultar(None, "1-1")
    with pytest.raises(ValueError):
        predio.consultar("Pudahuel", "sin rol")


def test_diferencia_queda_como_conflicto_y_no_reemplaza():
    f = ficha_tangata()
    ev = predio.consultar("Pudahuel", "1-1", cliente_falso(
        {"rol": "14111-1-1", "address": "AV CLAUDIO ARRAU 6810", "land_area": 1.2883, "land_area_unit": "ha"}))
    fila = next(x for x in predio.contraste(f, ev)["filas"] if x["clave"] == "superficie_terreno_m2")
    assert fila["resultado"] == "difiere" and fila["usable"]
    assert fila["sii"] == pytest.approx(12883) and "ha" in fila["nota"]

    predio.usar(f, ev, "superficie_terreno_m2")
    assert f.valor("superficie_terreno_m2") == 10067.0  # el valor vigente no cambia
    assert f.conflictos() == ["superficie_terreno_m2"]
    assert "SII Mapas vía Croma" in f.datos["superficie_terreno_m2"].alternativas[0].fuente
    # ya agregado: no se ofrece de nuevo
    fila = next(x for x in predio.contraste(f, ev)["filas"] if x["clave"] == "superficie_terreno_m2")
    assert not fila["usable"]


def test_ficha_confirmada_o_consulta_de_otro_rol_no_se_aplica():
    ev = predio.consultar("Pudahuel", "1-1", cliente_falso({"address": "OTRA 1", "land_area": 500}))
    f = ficha_tangata()
    f.confirmar()
    assert not any(x["usable"] for x in predio.contraste(f, ev)["filas"])

    f = ficha_tangata()
    f.registrar("rol_sii", "2-2", FUENTE_ARQUITECTO)
    c = predio.contraste(f, ev)
    assert c["vigente"] is False and not any(x["usable"] for x in c["filas"])


def test_no_encontrado_y_errores():
    ev = predio.consultar("Pudahuel", "1-1", cliente_falso(None))
    c = predio.contraste(ficha_tangata(), ev)
    assert c["encontrado"] is False and c["estado"] == "not_found"
    with pytest.raises(CromaError) as e:
        predio.consultar("Pudahuel", "1-1", cliente_falso({}, status=402))
    assert e.value.kind == "credits_exhausted"


def test_api_consulta_y_lleva_a_la_ficha(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from proyecto import cartera
    monkeypatch.setattr(cartera, "CARPETA", tmp_path)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from api.main import app

    c = TestClient(app)
    pid = c.post("/api/proyectos", json={"nombre": "Prueba SII"}).json()["id"]
    assert c.post(f"/api/proyectos/{pid}/predio").status_code == 400  # sin comuna ni rol
    for clave, valor in [("comuna", "Pudahuel"), ("rol_sii", "1-1"), ("direccion", "Calle Falsa 123")]:
        c.patch(f"/api/proyectos/{pid}/ficha", json={"clave": clave, "valor": valor})
    d = c.post(f"/api/proyectos/{pid}/predio").json()
    assert d["predio"]["modo"] == "respaldo"
    fila = next(x for x in d["predio"]["filas"] if x["clave"] == "direccion")
    assert fila["resultado"] == "difiere" and not fila["usable"]  # editada a mano: manda sobre el SII
    assert c.post(f"/api/proyectos/{pid}/predio/usar", json={"clave": "direccion"}).status_code == 400
    assert c.get(f"/api/proyectos/{pid}").json()["ficha"][0]["valor"] == "Calle Falsa 123"
