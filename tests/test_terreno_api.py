"""Paso 2 de solucion.md: el agente titular revisa el terreno en las capas públicas sin preguntar.

Sin red: las capas se reemplazan por respuestas fijas (ver test_territorio.py para el conector).
"""
import pytest

from proyecto import territorio as t
from proyecto.ficha import Ficha

MATTA = ("Edificio residencial en Av. Matta 520, comuna de Santiago, 12 pisos, 80 departamentos, "
         "60 estacionamientos, superficie construida 9.000 m2, terreno de 1.500 m2")
FUENTE = "capa CMN de zonas típicas (ArcGIS MINVU, ZT_MN)"


def terreno(zona_tipica=False, uperm="Residencial, vivienda y hospedaje", confiable=True):
    zt = ("Sector de las Calles Londres y París (Zona Típica o Pintoresca, Decreto Supremo N° 1679)."
          if zona_tipica else "Sin zona típica ni monumento a menos de 37 m (capa editada en 2019).")
    return t.Terreno(
        t.Punto(-70.64, -33.45, "520 MATTA", 99), 37,
        [t.Capa("prc", "Zona B", "PRC de Santiago (GeoIDE MINVU)", "Zona B"),
         t.Capa("zona_tipica", zona_tipica, FUENTE, zt),
         t.Capa("intersecta_cauce", False, t.FUENTE_CAUCES, "Sin cauces a menos de 37 m")],
        confiable=confiable, consultado="2026-12-06",
        zona={"ZONA": "B", "NOM": "Zona B", "UPERM": uperm})


@pytest.fixture
def capas(monkeypatch):
    """Reemplaza la consulta a las capas; guarda con qué se llamó."""
    llamadas = []

    def usar(respuesta):
        def falso(direccion, comuna, sup=None, http=None, punto=None, en_comuna=None):
            llamadas.append({"direccion": direccion, "comuna": comuna, "sup": sup, "punto": punto})
            if isinstance(respuesta, Exception):
                raise respuesta
            return respuesta
        monkeypatch.setattr("api.main.territorio.consultar", falso)
        return llamadas
    return usar


def preguntas(r):
    return [p["clave"] for p in r["mensajes"][-1].get("preguntas", [])]


def dato(r, clave):
    return next(c for c in r["ficha"] if c["clave"] == clave)


def test_el_mapa_responde_zona_tipica_y_cauce_sin_preguntar(api, capas):
    llamadas = capas(terreno())
    api.post("/api/proyectos", json={"nombre": "Matta"})
    r = api.post("/api/proyectos/matta/mensaje", json={"texto": MATTA}).json()
    assert dato(r, "zona_tipica")["valor"] == "no"
    assert dato(r, "zona_tipica")["fuente"].startswith(FUENTE)
    assert dato(r, "intersecta_cauce")["valor"] == "no"
    assert "zona_tipica" not in preguntas(r) and "intersecta_cauce" not in preguntas(r)
    assert llamadas[0]["sup"] == 1500 and llamadas[0]["comuna"] == "Santiago"
    assert "Revisé el terreno en los mapas oficiales" in r["mensajes"][-1]["texto"]
    assert r["terreno"]["zona"]["NOM"] == "Zona B"


def test_zona_tipica_activa_cmn_con_el_decreto_como_cita(api, capas):
    capas(terreno(zona_tipica=True))
    api.post("/api/proyectos", json={"nombre": "Londres"})
    r = api.post("/api/proyectos/londres/mensaje", json={"texto": MATTA}).json()
    zt = dato(r, "zona_tipica")
    assert zt["valor"] == "sí" and "Decreto Supremo N° 1679" in zt["cita"]
    activados = [c["id"] for c in r["mensajes"][-1]["tramites"]["activados"]]
    assert "cmn" in activados


def test_no_repite_la_consulta_si_nada_cambio(api, capas):
    llamadas = capas(terreno())
    api.post("/api/proyectos", json={"nombre": "Matta"})
    api.post("/api/proyectos/matta/mensaje", json={"texto": MATTA})
    r = api.post("/api/proyectos/matta/mensaje", json={"texto": "Rol SII: 3321-7"}).json()
    assert len(llamadas) == 1
    assert "Revisé el terreno" not in r["mensajes"][-1]["texto"]  # el resumen va una sola vez


def test_destino_que_no_calza_con_el_prc_avisa(api, capas):
    capas(terreno(uperm="Culto y cultura"))
    api.post("/api/proyectos", json={"nombre": "Parque"})
    r = api.post("/api/proyectos/parque/mensaje", json={"texto": MATTA}).json()
    assert "no aparece entre los usos permitidos" in r["mensajes"][-1]["texto"]


def test_ubicacion_dudosa_no_anota_nada(api, capas):
    capas(terreno(zona_tipica=True, confiable=False))
    api.post("/api/proyectos", json={"nombre": "Dudosa"})
    r = api.post("/api/proyectos/dudosa/mensaje", json={"texto": MATTA}).json()
    assert dato(r, "zona_tipica")["valor"] is None


def test_sin_mapas_el_agente_pregunta_como_siempre(api, capas):
    capas(t.TerritorioError("caído"))
    api.post("/api/proyectos", json={"nombre": "Caido"})
    r = api.post("/api/proyectos/caido/mensaje", json={"texto": MATTA}).json()
    assert dato(r, "zona_tipica")["valor"] is None
    assert r["mensajes"][-1]["texto"]  # responde igual


def test_lo_editado_a_mano_manda_sobre_la_capa(api, capas):
    capas(terreno(zona_tipica=True))
    api.post("/api/proyectos", json={"nombre": "Manual"})
    api.patch("/api/proyectos/manual/ficha", json={"clave": "zona_tipica", "valor": "no"})
    r = api.post("/api/proyectos/manual/mensaje", json={"texto": MATTA}).json()
    assert dato(r, "zona_tipica")["valor"] == "no"


# ---------------------------------------------------------------- conector

class TestConector:
    def test_punto_confirmado_no_geocodifica_y_es_confiable(self):
        llamadas = []

        def http(url, params):
            llamadas.append(url)
            if url in t.PRC_SERVICIOS:
                return {"layers": [{"id": 31, "name": "PRC_Santiago"}]}
            return {"features": []}
        r = t.consultar("Av. Matta 520", "Santiago", None, http, punto=t.Punto(-70.64, -33.457, "punto", 100))
        assert t.GEOCODER not in llamadas
        assert r.confiable  # sin zona a 25 m avisa, pero el punto es del proyecto
        assert any("certificado de informaciones previas" in a for a in r.avisos)

    def test_descarta_candidatos_fuera_de_la_comuna(self):
        def http(url, params):
            if url == t.GEOCODER:  # «Matta 520» en Viña del Mar: dentro de la caja de la RM
                return {"candidates": [{"address": "520 MATTA", "score": 99, "location": {"x": -71.43, "y": -33.04}}]}
            return {"layers": []} if url in t.PRC_SERVICIOS else {"features": []}
        r = t.consultar("Matta 520", "Santiago", None, http, en_comuna=lambda lat, lon: lat < -33.3)
        assert r.punto is None and not r.confiable

    @pytest.mark.parametrize("uso, uperm, avisa", [
        ("residencial", "Culto y cultura", True),
        ("residencial", "Residencial, vivienda y hospedaje", False),
        ("mixto", "Equipamiento de todo tipo", True),
        ("oficinas", "Equipamiento de todo tipo", False),
        ("residencial", "Según art. 2.3 de la Ordenanza Local", False),  # remite a la ordenanza: no opina
        ("estadio", "Culto y cultura", False),  # destino fuera de la tabla: no opina
        ("residencial", "", False),
        ("oficinas", "Revisar ordenaza local", False),  # así viene en la capa de Providencia
    ])
    def test_uso_no_calza(self, uso, uperm, avisa):
        assert bool(t.uso_no_calza(uso, {"ZONA": "F", "NOM": "Zona F", "UPERM": uperm}, "Santiago")) is avisa

    def test_ida_y_vuelta_del_terreno_guardado(self):
        original = terreno(zona_tipica=True)
        copia = t.Terreno.desde_dict(original.a_dict())
        assert copia.capa("zona_tipica").valor is True and copia.zona == original.zona
        assert copia.punto.lat == original.punto.lat


def test_usar_respeta_al_arquitecto():
    f = Ficha()
    f.registrar("zona_tipica", False, "editado por el arquitecto")
    t.usar(f, terreno(zona_tipica=True))
    assert f.valor("zona_tipica") is False


def test_punto_confirmado_en_el_mapa_lo_cuenta_el_agente_despues(api, capas, monkeypatch):
    llamadas = capas(terreno(uperm="Culto y cultura"))
    api.post("/api/proyectos", json={"nombre": "Mapa"})
    api.post("/api/proyectos/mapa/mensaje", json={"texto": "Necesito tramitar un edificio"})
    r = api.put("/api/proyectos/mapa/ubicacion", json={"direccion": "Av. Matta 520", "comuna": "Santiago",
                                                       "lat": -33.4578, "lon": -70.6399, "origen": "mapa"}).json()
    assert llamadas and llamadas[-1]["punto"] is not None  # usa el punto del mapa, sin geocodificar
    assert next(c for c in r["ficha"] if c["clave"] == "zona_tipica")["valor"] == "no"
    r = api.post("/api/proyectos/mapa/mensaje", json={"texto": "Es residencial, 80 departamentos"}).json()
    assert "no aparece entre los usos permitidos" in r["mensajes"][-1]["texto"]
