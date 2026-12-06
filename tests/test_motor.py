"""Plantilla, reglas por nodo y orquestador LangGraph."""
import sys
import uuid
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from proyecto import motor  # noqa: E402
from proyecto.ficha import Ficha  # noqa: E402
from proyecto.plantilla import cargar, catalogo  # noqa: E402


def ficha_monjitas(confirmar=True) -> Ficha:
    f = Ficha()
    for k, v in dict(direccion="Monjitas 690", comuna="Santiago", pisos=16, viviendas=581,
                     estacionamientos=116, superficie_terreno_m2=1854.96, zona_tipica=True,
                     abre_vias=False, intersecta_cauce=False).items():
        f.registrar(k, v, "prueba")
    if confirmar:
        f.confirmar()
    return f


def estados(f, o=None):
    return {n["id"]: n["estado"] for n in motor.vista(f, o)["nodos"]}


def test_plantilla_valida_y_con_catalogos():
    p = cargar()
    assert len(p.nodos) == 16
    assert catalogo(p.nodo("permiso").catalogo)  # el agente permiso tiene su catálogo
    assert all(p.nodo(n).agente for n in [t.id for t in p.tramites()])


def test_opcion_b_antes_de_confirmar():
    f = Ficha()
    f.registrar("direccion", "Monjitas 690", "prueba")
    e = estados(f)
    assert e["cmn"] == "falta_dato" and e["serviu"] == "falta_dato"
    assert e["cip"] == "pendiente" and e["anteproyecto"] == "descartado"


def test_rm_es_zona_saturada_y_activa_sea():
    assert "sea" in motor.aplicables(ficha_monjitas())


def test_flujo_completo_paralelo_observacion_y_retomar():
    f = ficha_monjitas()
    hilo = f"test-{uuid.uuid4().hex[:8]}"
    o = motor.Orquestador(hilo)
    o.iniciar(f, motor.aplicables(f))
    e = estados(f, o)
    assert e["cip"] == "en_curso" and e["factibilidad"] == "en_curso"
    assert e["cmn"] == "pendiente"  # espera el CIP

    o.responder("cip", "envio")
    assert estados(f, o)["cip"] == "esperando"
    o.responder("cip", "resolucion", resultado="aprobado")
    assert estados(f, o)["cmn"] == "en_curso"  # el CIP llegó por la arista

    o.responder("cmn", "envio")
    o.responder("cmn", "resolucion", resultado="observado", nota="Falta fotomontaje")
    assert estados(f, o)["cmn"] == "observado"

    o2 = motor.Orquestador(hilo)  # otro proceso retoma el mismo expediente
    for n in ["cmn", "imiv", "factibilidad", "aporte"]:
        o2.responder(n, "envio")
        o2.responder(n, "resolucion", resultado="aprobado")
    e = estados(f, o2)
    assert e["permiso"] == "en_curso"
    assert e["sea"] == "en_curso"  # la RCA se exige en la recepción, no bloquea el permiso


def test_no_se_puede_saltar_el_envio():
    f = ficha_monjitas()
    o = motor.Orquestador(f"test-{uuid.uuid4().hex[:8]}")
    o.iniciar(f, motor.aplicables(f))
    with pytest.raises(ValueError):
        o.responder("cip", "resolucion", resultado="aprobado")
