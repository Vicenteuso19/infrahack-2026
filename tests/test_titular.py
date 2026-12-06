"""Agente titular sin LLM: responde con texto fijo y el pie verificable lo arma el código."""
from proyecto import titular
from proyecto.extraccion import Fragmento
from proyecto.ficha import Ficha


def test_sin_llm_responde_con_texto_fijo(monkeypatch):
    monkeypatch.setattr(titular, "llm_configurado", lambda: False)
    monkeypatch.setattr("proyecto.extraccion.llm_configurado", lambda: False)
    ficha = Ficha()
    r = titular.responder(ficha, [Fragmento("Edificio de 80 departamentos en la comuna de Providencia.", "conversación")],
                          "hola", [])
    assert "Redacción: texto fijo" in r
    assert "Anoté:" in r and "Viviendas: 80" in r
    assert "Deduje" in r  # flujo IMIV estimado con las viviendas
    assert "Define si aplica IMIV" not in r


def test_pie_no_llega_al_historial():
    texto = "Hola" + titular._pie({"anotados": []}, "llm", "llm")
    assert titular._sin_pie(texto) == "Hola"
