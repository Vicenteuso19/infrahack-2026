"""La carpeta de cada agente: cada campo de la solicitud lleva la fuente del dato que lo llenó."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from proyecto import cartera, motor  # noqa: E402
from proyecto.ficha import Ficha  # noqa: E402


def _ficha() -> Ficha:
    f = Ficha()
    for clave, valor in [("direccion", "Av. Siempre Viva 742"), ("comuna", "Macul"), ("viviendas", "40"),
                         ("zona_tipica", "no"), ("intersecta_cauce", "no"), ("abre_vias", "no")]:
        f.registrar(clave, valor, "conversación")
    return f


def _nodo(vista, id):
    return next(n for n in vista["nodos"] if n["id"] == id)


def test_borrador_antes_de_confirmar_con_fuentes():
    c = _nodo(motor.vista(_ficha(), None), "cip")["carpeta"]
    assert c["borrador"]
    solicitud = next(a for a in c["archivos"] if a["tipo"] == "solicitud")
    campos = {x["clave"]: x for x in solicitud["campos"]}
    assert campos["direccion"]["valor"] == "Av. Siempre Viva 742"
    assert campos["direccion"]["fuente"] == "conversación"
    assert campos["rol_sii"]["valor"] is None  # falta: se marca, no se inventa
    checklist = next(a for a in c["archivos"] if a["tipo"] == "checklist")
    assert not any(i["texto"].startswith(("Base", "Fuentes")) for i in checklist["items"])


def test_descartados_y_entradas_no_tienen_carpeta():
    v = motor.vista(_ficha(), None)
    assert _nodo(v, "cmn")["carpeta"] is None
    assert _nodo(v, "proyecto")["carpeta"] is None


def test_no_se_confirma_con_un_tramite_por_decidir():
    f = Ficha()
    for clave, valor in [("direccion", "Av. Siempre Viva 742"), ("comuna", "Macul"), ("viviendas", "40")]:
        f.registrar(clave, valor, "conversación")
    p = cartera.Proyecto(id="prueba-carpeta", nombre="Prueba", ficha=f.a_dict())
    with pytest.raises(ValueError, match="Falta decidir"):
        cartera.confirmar(p)
