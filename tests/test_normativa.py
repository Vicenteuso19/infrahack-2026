"""Las reglas del código contra la evidencia del equipo (docs/fuentes/reglas/*.md y la DDU 555).

Los tests marcados xfail son brechas conocidas entre el código y esa evidencia. Son estrictos:
si alguien arregla una, el test falla y avisa para quitarle la marca.
"""
from datetime import date

import pytest

from proyecto import organismos, plantilla, plazos
from proyecto.ficha import Ficha
from proyecto.plantilla import BLOQUEAN


def ficha(**datos) -> Ficha:
    f = Ficha()
    for clave, valor in datos.items():
        assert f.registrar(clave, valor, "prueba"), clave
    return f


def consulta(nodo, **datos):
    return organismos.consulta(nodo, ficha(**datos))


# ------------------------------------------------------------------ IMIV (DS 30/2017 MTT, art. 1.2.6)
@pytest.mark.parametrize("flujo,categoria", [
    (19.99, None), (20, "básico"), (80, "básico"), (80.01, "intermedio"),
    (250, "intermedio"), (250.01, "mayor")])
def test_categorias_imiv_y_limite_exacto(flujo, categoria):
    assert organismos.categoria_imiv(flujo) == categoria


def test_exencion_imiv_pide_confirmar_otros_modos():
    c = consulta("imiv", direccion="Calle 1", comuna="Santiago", viviendas=10, flujo_hora_punta_veh=10)
    assert c.aplica is False
    assert "40 viajes/h" in c.regla and "art. 1.2.6" in c.regla


@pytest.mark.xfail(strict=True, reason="Con una tasa estimada (no declarada) el motor declara la exención; la "
                   "evidencia dice que sin la tabla verificada debe quedar por verificar (docs/fuentes/reglas/imiv.md)")
def test_exencion_imiv_no_sale_de_una_tasa_estimada():
    assert consulta("imiv", direccion="Calle 1", comuna="Santiago", viviendas=50).aplica is None


# ------------------------------------------------------------------ SEA (DS 40/2012 MMA, art. 3 h.1)
BASE_SEA = dict(direccion="Calle 1", comuna="Santiago", uso="residencial")


@pytest.mark.parametrize("datos,aplica", [
    (dict(viviendas=300, superficie_terreno_m2=5_000, estacionamientos=100), True),
    (dict(viviendas=299, superficie_terreno_m2=5_000, estacionamientos=100), False),
    (dict(viviendas=100, superficie_terreno_m2=70_000, estacionamientos=100), True),   # 7 ha
    (dict(viviendas=100, superficie_terreno_m2=69_999, estacionamientos=100), False),
    (dict(viviendas=300, superficie_terreno_m2=5_000, estacionamientos=100, zona_saturada="no"), False),
    (dict(viviendas=100), None),  # faltan datos: no se descarta
])
def test_umbrales_sea_en_zona_saturada(datos, aplica):
    assert consulta("sea", **BASE_SEA, **datos).aplica is aplica


@pytest.mark.xfail(strict=True, reason="h.1.4 (≥1.000 estacionamientos) vale solo para edificios de uso público; "
                   "el motor lo aplica a todo proyecto (docs/fuentes/reglas/sea_aporte.md)")
def test_mil_estacionamientos_no_activan_sea_en_un_edificio_residencial():
    c = consulta("sea", **BASE_SEA, viviendas=100, superficie_terreno_m2=5_000, estacionamientos=1_000)
    assert c.aplica is not True


# ------------------------------------------------------------------ plazos de la DOM (Ley 21.826, DDU 555)
def arista(origen, destino):
    return next((a for a in plantilla.cargar().aristas if (a.origen, a.destino) == (origen, destino)), None)


def test_plazos_de_la_plantilla_coinciden_con_el_motor_de_plazos():
    n = plantilla.cargar().nodo
    assert f"{plazos.plazo_revision('edificacion')} días hábiles" in n("permiso").plazo
    assert f"{plazos.plazo_revision('edificacion', con_ri=True)} con revisor" in n("permiso").plazo
    assert f"{plazos.plazo_revision('recepcion')} días hábiles" in n("recepcion").plazo
    assert plazos.VIGENCIA == date(2026, 6, 24)


def test_imiv_plazo_son_dias_corridos():
    assert "45 días corridos" in plantilla.cargar().nodo("imiv").plazo


# ------------------------------------------------------------------ dependencias (docs/fuentes/reglas/dom_dependencias.md)
def test_rca_no_bloquea_el_permiso_sino_la_recepcion():
    assert arista("sea", "permiso") is None
    assert arista("sea", "recepcion").tipo == "alimenta"


def test_anteproyecto_es_opcional_y_la_factibilidad_precede_al_proyecto_sanitario():
    p = plantilla.cargar()
    assert p.nodo("anteproyecto").regla == "opcional"
    assert arista("factibilidad", "proy_sanitario") is not None


@pytest.mark.parametrize("destino", ["proy_sanitario", "serviu", "te1"])
def test_orden_con_el_permiso_es_practico_no_legal(destino):
    assert arista("permiso", destino).tipo == "orden_practico"


def test_aporte_se_calcula_para_el_permiso_y_se_paga_para_la_recepcion():
    assert arista("aporte", "permiso") and arista("aporte", "recepcion")


def test_cmn_y_dga_quedan_por_verificar_ante_el_permiso():
    assert arista("cmn", "permiso").tipo == "por_verificar"
    assert arista("dga_cauce", "permiso").tipo == "por_verificar"


@pytest.mark.xfail(strict=True, reason="Para IMIV básico o intermedio el permiso solo exige el comprobante de ingreso; "
                   "la aprobación se exige para la recepción (LGUC 172). Hoy el grafo bloquea el permiso hasta aprobarlo")
def test_imiv_no_bloquea_el_permiso_hasta_su_aprobacion():
    assert arista("imiv", "permiso").tipo not in BLOQUEAN
