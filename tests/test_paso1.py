"""Paso 1: ficha, extracción y qué preguntarle a cada organismo."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from proyecto.extraccion import Fragmento, cita_valida, extraer_con_reglas  # noqa: E402
from proyecto.ficha import FUENTE_ARQUITECTO, Ficha, convertir  # noqa: E402
from proyecto.organismos import categoria_imiv, plan  # noqa: E402

EJEMPLO = ("Es un edificio residencial de 12 pisos en Av. Providencia 1234, comuna de Providencia. "
           "Tiene 80 departamentos y 90 estacionamientos, con una superficie construida de 9.600 m2. "
           "El terreno de 1.800 m2 está en zona típica. No abre vías.")


def ficha_ejemplo() -> Ficha:
    ficha = Ficha()
    for e in extraer_con_reglas(Fragmento(EJEMPLO, "conversación")):
        ficha.registrar(e.campo, e.valor, e.fuente, e.cita)
    return ficha


def test_extrae_el_caso_providencia_con_citas():
    ficha = ficha_ejemplo()
    assert ficha.valor("pisos") == 12
    assert ficha.valor("viviendas") == 80
    assert ficha.valor("estacionamientos") == 90
    assert ficha.valor("superficie_construida_m2") == 9600
    assert ficha.valor("superficie_terreno_m2") == 1800
    assert ficha.valor("comuna") == "Providencia"
    assert ficha.valor("direccion") == "Av. Providencia 1234"
    assert ficha.valor("uso") == "residencial"
    assert ficha.valor("zona_tipica") is True
    assert ficha.valor("abre_vias") is False
    for dato in ficha.datos.values():
        assert dato.fuente == "conversación"
        assert cita_valida(dato.cita, EJEMPLO)


@pytest.mark.parametrize("clave,entrada,esperado", [
    ("superficie_construida_m2", "1.250,5", 1250.5),
    ("superficie_construida_m2", "1.250", 1250),
    ("viviendas", "1.200", 1200),
    ("abre_vias", "sí", True),
    ("zona_tipica", "No", False),
])
def test_convertir_formatos_chilenos(clave, entrada, esperado):
    assert convertir(clave, entrada) == esperado


def test_conflicto_entre_fuentes_y_resolucion():
    ficha = Ficha()
    ficha.registrar("viviendas", 80, "conversación", "80 departamentos")
    ficha.registrar("viviendas", 84, "memoria.pdf, p. 2", "84 unidades de vivienda")
    assert ficha.conflictos() == ["viviendas"]
    ficha.registrar("direccion", "Av. Providencia 1234", "conversación")
    ficha.registrar("comuna", "Providencia", "conversación")
    assert ficha.puede_confirmarse()[0] is False
    ficha.resolver("viviendas", 1)
    assert ficha.valor("viviendas") == 84 and not ficha.conflictos()
    ficha.confirmar()
    assert ficha.confirmada


def test_edicion_del_arquitecto_manda():
    ficha = Ficha()
    ficha.registrar("pisos", 12, "conversación")
    ficha.registrar("pisos", 14, FUENTE_ARQUITECTO)
    ficha.registrar("pisos", 12, "memoria.pdf, p. 1")
    assert ficha.valor("pisos") == 14 and not ficha.conflictos()


def test_no_confirma_sin_datos_minimos():
    with pytest.raises(ValueError):
        Ficha().confirmar()


def test_plan_providencia_sigue_el_flujo_de_solucion_md():
    por_nodo = {c.nodo: c for c in plan(ficha_ejemplo())}
    assert por_nodo["cip"].aplica is True
    assert por_nodo["factibilidad"].aplica is True
    assert por_nodo["cmn"].aplica is True  # zona típica
    assert por_nodo["sea"].aplica is False  # 80 viviendas, bajo todos los umbrales
    assert por_nodo["serviu"].aplica is False  # no abre vías
    assert por_nodo["imiv"].aplica is True  # estimado: 80 viv × 0,30 = 24 veh/h → básico
    assert "básico" in por_nodo["imiv"].regla
    assert "flujo_hora_punta_veh" in por_nodo["imiv"].falta
    assert "rol_sii" in por_nodo["cip"].falta
    assert "Av. Providencia 1234, Providencia" in por_nodo["cip"].pregunta


def test_sea_aplica_solo_con_umbral_y_zona_saturada():
    ficha = Ficha()
    for clave, valor in [("viviendas", 320), ("estacionamientos", 300),
                         ("superficie_terreno_m2", 12_000)]:
        ficha.registrar(clave, valor, "conversación")
    sea = lambda: next(c for c in plan(ficha) if c.nodo == "sea")  # noqa: E731
    assert sea().aplica is None  # falta zona saturada
    ficha.registrar("zona_saturada", True, "conversación")
    assert sea().aplica is True
    ficha.registrar("zona_saturada", False, FUENTE_ARQUITECTO)
    assert sea().aplica is False


@pytest.mark.parametrize("flujo,categoria", [(10, None), (20, "básico"), (80, "básico"),
                                             (81, "intermedio"), (250, "intermedio"), (251, "mayor")])
def test_categorias_imiv(flujo, categoria):
    assert categoria_imiv(flujo) == categoria
