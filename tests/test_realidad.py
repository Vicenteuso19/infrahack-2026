"""Casos de la realidad: cómo escribe la gente los datos y qué pasa en un proyecto que avanza.

Lo que hoy falla queda como xfail(strict=True) con el motivo: cuando se arregle, la prueba avisa
(XPASS) y hay que quitarle la marca. La extracción se prueba con las reglas (sin LLM), que es el
respaldo cuando el modelo no responde.
"""
import io

import pytest

from proyecto.extraccion import Fragmento, extraer_con_reglas
from proyecto.ficha import convertir
from test_flujo_api import editar, evento, nuevo, tramites


def falla(motivo):
    return pytest.mark.xfail(strict=True, reason=motivo)


FRASES = [
    ("Edificio de 18 pisos más 2 subterráneos", {"pisos": 18}),
    ("Son 320 deptos. y 140 estac.", {"viviendas": 320, "estacionamientos": 140}),
    ("Superficie construida total: 21.800,50 m²", {"superficie_construida_m2": 21800.5}),
    ("El predio no está en zona típica", {"zona_tipica": False}),
    ("Contempla 3 torres de 12, 15 y 18 pisos", {"pisos": 18}),
    ("ROL SII N° 1234-56", {"rol_sii": "1234-56"}),
    ("Avenida Brasil 1450, Santiago", {"direccion": "Avenida Brasil 1450", "comuna": "Santiago"}),
    ("Ubicado en Ñuñoa, Región Metropolitana de Santiago", {"comuna": "Ñuñoa"}),
    ("unos 300 departamentos aproximadamente", {"viviendas": 300}),
    ("No abre ni modifica vías", {"abre_vias": False}),
    ("Edificio de oficinas de 10 pisos", {"uso": "oficinas", "pisos": 10}),
    ("320 departamentos en 2 torres, 1 local comercial", {"viviendas": 320}),
    # arregladas: antes fallaban
    ("El proyecto no se emplaza en zona típica", {"zona_tipica": False}),
    ("El predio se ubica fuera de la zona típica", {"zona_tipica": False}),
    ("Etapa 1: 150 viviendas. Etapa 2: 170 viviendas. Total 320 viviendas", {"viviendas": 320}),
    ("sup. construida 21800 m2, sup. terreno 2350 m2", {"superficie_construida_m2": 21800, "superficie_terreno_m2": 2350}),
    ("El terreno tiene 2.350 m2 y se construirán 21.800 m2", {"superficie_terreno_m2": 2350, "superficie_construida_m2": 21800}),
    ("rol de avalúo 1234-56", {"rol_sii": "1234-56"}),
    ("Ubicado en calle Los Aromos 455, comuna de Viña del Mar", {"comuna": "Viña del Mar"}),
    ("Proyecto sin estacionamientos", {"estacionamientos": 0}),
    ("Uso mixto: 200 viviendas y locales comerciales", {"uso": "mixto"}),
    # controles: los arreglos no deben inventar
    ("El predio está en zona típica", {"zona_tipica": True}),
    ("Se emplaza dentro de una zona típica", {"zona_tipica": True}),
    ("Avenida Independencia 1200, comuna de Recoleta", {"comuna": "Recoleta"}),
    ("140 estacionamientos, sin estacionamientos de visita", {"estacionamientos": 140}),
    ("Edificio de 200 viviendas", {"uso": None}),
]


@pytest.mark.parametrize("texto,esperado", FRASES)
def test_extraccion_de_frases_reales(texto, esperado):
    sacado = {e.campo: convertir(e.campo, e.valor) for e in extraer_con_reglas(Fragmento(texto, "prueba"))}
    assert {c: sacado.get(c) for c in esperado} == esperado


BASE = dict(direccion="Avenida Brasil 1450", comuna="Santiago", viviendas=320, pisos=18, uso="residencial",
            estacionamientos=140, superficie_construida_m2=21800, superficie_terreno_m2=2350, rol_sii="2345-18",
            flujo_hora_punta_veh=90, zona_tipica="no", intersecta_cauce="no", abre_vias="no", zona_saturada="si")


def mensaje(api, pid, texto):
    r = api.post(f"/api/proyectos/{pid}/mensaje", json={"texto": texto})
    assert r.status_code == 200, r.text
    return r.json()


def confirmado(api):
    pid = nuevo(api)
    editar(api, pid, **BASE)
    assert api.post(f"/api/proyectos/{pid}/confirmar").status_code == 200
    return pid


def test_dos_documentos_que_se_contradicen_bloquean_la_confirmacion(api):
    pid = nuevo(api)
    mensaje(api, pid, "Memoria: edificio de 18 pisos con 320 departamentos en Avenida Brasil 1450, comuna de Santiago.")
    d = mensaje(api, pid, "Según el ICE son 334 departamentos")
    assert "viviendas" in d["conflictos"]
    assert not d["puede_confirmarse"]["ok"]


def test_el_mismo_numero_escrito_distinto_no_es_conflicto(api):
    pid = nuevo(api)
    mensaje(api, pid, "Superficie construida: 21.800 m2. Edificio en Santiago.")
    mensaje(api, pid, "La superficie construida es 21800 m2")
    d = mensaje(api, pid, "superficie construida 21.800,00 m2")
    assert "superficie_construida_m2" not in d["conflictos"]


def test_dos_rondas_de_observaciones_en_el_mismo_tramite(api):
    pid = confirmado(api)
    assert evento(api, pid, "cip", "envio").status_code == 200
    evento(api, pid, "cip", "resolucion", resultado="observado", puntos=[{"texto": "Falta certificado de avalúo"}])
    o = tramites(api.get(f"/api/proyectos/{pid}").json())["cip"]["observacion"]
    api.post(f"/api/proyectos/{pid}/observaciones/{o['id']}/puntos/{o['puntos'][0]['id']}",
             json={"respuesta": "Se adjunta", "resuelto": True})
    assert evento(api, pid, "cip", "envio").status_code == 200
    evento(api, pid, "cip", "resolucion", resultado="observado",
           puntos=[{"texto": "El certificado está vencido"}, {"texto": "Falta la firma del arquitecto"}])
    n = tramites(api.get(f"/api/proyectos/{pid}").json())["cip"]
    assert n["observacion"]["total"] == 2 and n["observacion"]["resueltos"] == 0  # se ve la ronda vigente
    assert sum(a["tipo"] == "respuesta" for a in n["carpeta"]["archivos"]) == 1
    assert evento(api, pid, "cip", "resolucion", resultado="aprobado").status_code == 409  # sin reenviar, no


def test_doble_clic_en_enviar_no_duplica_el_tramite(api):
    pid = confirmado(api)
    assert evento(api, pid, "cip", "envio").status_code == 200
    assert evento(api, pid, "cip", "envio").status_code == 409
    assert tramites(api.get(f"/api/proyectos/{pid}").json())["cip"]["estado"] == "esperando"


def test_pdf_escaneado_y_archivo_que_no_es_pdf(api):
    from pypdf import PdfWriter
    pid = nuevo(api)
    w = PdfWriter()
    w.add_blank_page(612, 792)
    b = io.BytesIO()
    w.write(b)
    r = api.post(f"/api/proyectos/{pid}/pdf", files={"archivo": ("escaneo.pdf", b.getvalue(), "application/pdf")})
    assert r.status_code == 200 and "escaneo" in r.json()["mensajes"][-1]["texto"]
    r = api.post(f"/api/proyectos/{pid}/pdf", files={"archivo": ("falso.pdf", b"hola", "application/pdf")})
    assert r.status_code == 400


@falla("el proyecto cambia tras confirmar y el único camino es reiniciar: faltan los cambios registrados")
def test_el_proyecto_cambia_despues_de_confirmar(api):
    pid = confirmado(api)
    r = api.patch(f"/api/proyectos/{pid}/ficha", json={"clave": "viviendas", "valor": "340"})
    assert r.status_code == 200


def test_proyecto_no_residencial_avisa_que_la_plantilla_es_residencial(api):
    pid = nuevo(api)
    d = mensaje(api, pid, "Edificio de oficinas de 10 pisos en Avenida Apoquindo 3000, comuna de Las Condes")
    assert "residencial" in d["mensajes"][-1]["texto"].lower()


def test_las_reglas_completan_lo_que_el_llm_no_devolvio(monkeypatch):
    import proyecto.extraccion as ext
    from proyecto.extraccion import Extraido
    monkeypatch.setattr(ext, "llm_configurado", lambda: True)
    monkeypatch.setattr(ext, "extraer_con_llm", lambda fr: [Extraido("viviendas", 320, "prueba", "")])
    datos, metodo = ext.extraer([Fragmento("Son 999 departamentos. Rol de avalúo 1234-56", "prueba")])
    valores = {e.campo: e.valor for e in datos}
    assert valores["viviendas"] == 320  # lo del modelo manda: las reglas no lo pisan
    assert valores["rol_sii"] == "1234-56" and metodo == "llm + reglas"
