"""Agente titular: el texto lo redacta el LLM; las tarjetas verificables las arma el código."""
from proyecto import titular
from proyecto.extraccion import Fragmento
from proyecto.ficha import Ficha


def _sin_llm(monkeypatch):
    monkeypatch.setattr(titular, "llm_configurado", lambda: False)
    monkeypatch.setattr("proyecto.extraccion.llm_configurado", lambda: False)


def test_sin_llm_responde_con_texto_fijo_y_tarjetas(monkeypatch):
    _sin_llm(monkeypatch)
    ficha = Ficha()
    r = titular.responder(ficha, [Fragmento("Edificio de 80 departamentos en la comuna de Providencia.", "conversación")],
                          "hola", [])
    assert r["meta"]["redaccion"] == "texto fijo"
    assert {a["clave"] for a in r["anotados"]} >= {"viviendas", "comuna"}
    assert {x["clave"] for x in r["deducidos"]} == {"flujo_hora_punta_veh", "zona_saturada"}
    assert any(t["id"] == "imiv" for t in r["tramites"]["activados"])
    assert len(r["preguntas"]) <= 2


def test_boton_si_no_entra_a_la_ficha(monkeypatch):
    _sin_llm(monkeypatch)
    ficha = Ficha()
    titular.responder(ficha, [Fragmento("Edificio de 80 departamentos en la comuna de Providencia.", "conversación")])
    r = titular.responder(ficha, [], "cauce → No", [],
                          [titular.respuesta_directa("intersecta_cauce", False, "¿El predio toca algún cauce?")])
    assert ficha.valor("intersecta_cauce") is False
    assert any(t["id"] == "dga_cauce" for t in r["tramites"]["descartados"])


def test_ficha_vacia_no_interroga(monkeypatch):
    _sin_llm(monkeypatch)
    r = titular.responder(Ficha(), [Fragmento("hola", "conversación")], "hola", [])
    assert r["preguntas"] == [] and not r["completa"]
