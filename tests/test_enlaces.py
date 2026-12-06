"""Leer documentos desde un link (Firecrawl o descarga directa), sin red ni créditos."""
import sys
from pathlib import Path

import pytest
import requests

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from proyecto import enlaces  # noqa: E402
from proyecto.extraccion import Fragmento  # noqa: E402

PDF = RAIZ / "docs" / "fuentes" / "formularios" / "chileatiende_seim_ficha.pdf"
LINK = "https://firma.sea.gob.cl/publicaciones/2025/06/17/rca.pdf"


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    for v in ("FIRECRAWL_API_KEY", "FIRECRAWL_KEY", "VELUM_BASE_URL", "VELUM_MODEL"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setattr(enlaces, "validar", lambda url: url)  # sin DNS

    def prohibido(*a, **k):
        raise AssertionError("los tests no deben salir a internet")
    monkeypatch.setattr(requests, "get", prohibido)
    monkeypatch.setattr(requests, "post", prohibido)


class Respuesta:
    def __init__(self, status: int, cuerpo: dict):
        self.status_code, self._cuerpo = status, cuerpo

    def json(self):
        return self._cuerpo


def test_links_del_mensaje():
    texto = f"Mira la RCA {LINK}. Y esta (https://www.monumentos.gob.cl/acta.pdf), y otra vez {LINK}"
    assert enlaces.links(texto) == [LINK, "https://www.monumentos.gob.cl/acta.pdf"]
    assert enlaces.sin_links(texto) == "Mira la RCA . Y esta ( ), y otra vez"
    assert enlaces.links("sin links") == []


@pytest.mark.parametrize("url", ["file:///etc/passwd", "ftp://sitio.cl/a.pdf", "http://localhost:8000/api",
                                 "http://127.0.0.1/x", "http://10.0.0.5/x", "http://169.254.169.254/latest",
                                 "http://[::1]/x", "http://intranet.local/x"])
def test_solo_sitios_publicos(url, monkeypatch):
    monkeypatch.undo()  # validar de verdad (sin parche); las IP literales no consultan DNS
    with pytest.raises(enlaces.LinkError):
        enlaces.validar(url)


def test_firecrawl_lee_por_pagina(monkeypatch):
    monkeypatch.setenv("FIRECRAWL_KEY", "fc-prueba")
    pedido = {}

    def post(url, headers, json, timeout):
        pedido.update(url=url, auth=headers["Authorization"], body=json)
        return Respuesta(200, {"success": True, "data": {
            "markdown": "todo",
            "metadata": {"title": "RCA Tangata Manu", "statusCode": 200, "numPages": 2, "totalPages": 90},
            "pages": [{"pageNumber": 1, "markdown": "Resolución exenta"},
                      {"pageNumber": 3, "markdown": "3 torres de 12 pisos y 352 viviendas"},
                      {"pageNumber": 4, "markdown": "   "}]}})
    monkeypatch.setattr(requests, "post", post)

    lectura = enlaces.leer(LINK)
    assert pedido["url"] == enlaces.FIRECRAWL_URL and pedido["auth"] == "Bearer fc-prueba"
    assert pedido["body"]["parsers"] == [{"type": "pdf", "pages": True, "maxPages": enlaces.MAX_PAGINAS}]
    assert lectura.metodo == "Firecrawl"
    assert [f.fuente for f in lectura.fragmentos] == ["RCA Tangata Manu, p. 1", "RCA Tangata Manu, p. 3"]
    assert lectura.aviso == "El documento tiene 90 páginas: leí las primeras 2."


def test_si_firecrawl_falla_descarga_directo(monkeypatch):
    monkeypatch.setenv("FIRECRAWL_KEY", "fc-prueba")
    monkeypatch.setattr(requests, "post", lambda *a, **k: Respuesta(402, {}))
    monkeypatch.setattr(enlaces, "_descargar", lambda url: (PDF.read_bytes(), "application/pdf", url))
    lectura = enlaces.leer(LINK)
    assert lectura.metodo == "descarga directa" and lectura.fragmentos
    assert "no quedan créditos" in lectura.aviso and "descarga directa" in lectura.aviso


def test_sin_clave_lee_pdf_directo_con_paginas(monkeypatch):
    monkeypatch.setattr(enlaces, "_descargar", lambda url: (PDF.read_bytes(), "application/octet-stream", url))
    lectura = enlaces.leer(LINK)
    assert lectura.metodo == "descarga directa" and lectura.nombre == "firma.sea.gob.cl/rca.pdf"
    assert lectura.fragmentos[0].fuente == "firma.sea.gob.cl/rca.pdf, p. 1"


def test_sin_clave_lee_pagina_web(monkeypatch):
    html = (b"<html><head><title>Ficha del proyecto</title><style>x{}</style></head>"
            b"<body><p>Edificio de 15 pisos</p><script>alert(1)</script><p>Comuna de Maip&uacute;</p></body></html>")
    monkeypatch.setattr(enlaces, "_descargar", lambda url: (html, "text/html; charset=utf-8", url))
    lectura = enlaces.leer("https://sitio.cl/proyecto")
    assert lectura.nombre == "Ficha del proyecto"
    texto = lectura.fragmentos[0].texto
    assert "15 pisos" in texto and "Maipú" in texto and "alert" not in texto


def test_tipo_no_soportado(monkeypatch):
    monkeypatch.setattr(enlaces, "_descargar", lambda url: (b"PK...", "application/zip", url))
    with pytest.raises(enlaces.LinkError):
        enlaces.leer("https://sitio.cl/a.zip")


def test_chat_con_link_llena_la_ficha_con_la_pagina(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from proyecto import cartera, titular
    monkeypatch.setattr(cartera, "CARPETA", tmp_path)
    monkeypatch.setattr(titular, "llm_configurado", lambda: False)
    monkeypatch.setattr("proyecto.extraccion.llm_configurado", lambda: False)
    sys.path.insert(0, str(RAIZ))
    from api import main

    def leer(url):
        if "roto" in url:
            raise enlaces.LinkError("El sitio respondió con error 404.")
        return enlaces.Lectura(url, "RCA Tangata Manu", "Firecrawl", [
            Fragmento("El proyecto contempla 352 viviendas en la comuna de Pudahuel.", "RCA Tangata Manu, p. 3")])
    monkeypatch.setattr(enlaces, "leer", leer)

    c = TestClient(main.app)
    pid = c.post("/api/proyectos", json={"nombre": "Prueba link"}).json()["id"]
    d = c.post(f"/api/proyectos/{pid}/mensaje", json={"texto": f"Te paso la RCA: {LINK}"}).json()
    lecturas = d["mensajes"][-1]["lecturas"]
    assert lecturas[0].startswith("🔗 Leí **RCA Tangata Manu** con Firecrawl")
    viviendas = next(x for x in d["ficha"] if x["clave"] == "viviendas")
    assert viviendas["valor"] == "352" and viviendas["fuente"] == "RCA Tangata Manu, p. 3"

    d = c.post(f"/api/proyectos/{pid}/mensaje", json={"texto": "https://sitio.cl/roto.pdf"}).json()
    ultimo = d["mensajes"][-1]
    assert "No pude leer https://sitio.cl/roto.pdf" in ultimo["lecturas"][0]
    assert "No pude leer el documento del link" in ultimo["texto"]
