"""Ubicación: límites, caché, persistencia e integridad de fichas confirmadas."""
import json

import pytest

from proyecto import ubicacion, cartera

PUNTO = {"lat": -33.4369916, "lon": -70.646913}
CUERPO = {**PUNTO, "direccion": "Monjitas 690", "comuna": "Santiago", "origen": "manual"}


@pytest.fixture(autouse=True)
def cache_aislada(tmp_path, monkeypatch):
    monkeypatch.setattr(ubicacion, "CACHE", tmp_path / "geocodificacion.sqlite")


def test_cubre_las_52_comunas_de_la_rm():
    nombres = {f["properties"]["comuna"] for f in ubicacion.comunas()["features"]}
    assert nombres == set(ubicacion.COMUNAS_RM) and len(nombres) == 52
    with pytest.raises(ValueError, match="52 comunas"):
        ubicacion.comuna("Valparaíso")


@pytest.mark.parametrize("comuna,lat,lon", [
    ("Las Condes", -33.4170, -70.5800), ("Maipú", -33.5110, -70.7570), ("Puente Alto", -33.6117, -70.5758),
    ("Providencia", -33.4250, -70.6110), ("San Bernardo", -33.5925, -70.6996), ("Melipilla", -33.6890, -71.2150),
    ("Colina", -33.2000, -70.6700), ("Vitacura", -33.3900, -70.5700)])
def test_puntos_conocidos_caen_en_su_comuna(comuna, lat, lon):
    assert ubicacion.contiene(comuna, lat, lon)
    assert not ubicacion.contiene("Santiago", lat, lon) or comuna == "Santiago"


def test_limites_y_puntos_no_finitos():
    assert ubicacion.contiene("santiago", **PUNTO)
    assert not ubicacion.contiene("Ñuñoa", **PUNTO)
    assert not ubicacion.contiene("Santiago", -33.04, -71.6)
    assert not ubicacion.contiene("Santiago", float("nan"), -70.6)
    assert ubicacion.comuna("nunoa")["properties"]["comuna"] == "Ñuñoa"


def test_anillos_con_huecos_y_bordes():
    a = [[0,0],[2,0],[2,2],[0,2],[0,0]]
    assert ubicacion._anillo(1, 1, a)
    assert ubicacion._anillo(0, 1, a)
    assert not ubicacion._anillo(3, 1, a)


def test_busqueda_filtra_fuera_de_comuna_y_reutiliza_cache(monkeypatch):
    llamadas=[]
    class Respuesta:
        def raise_for_status(self): pass
        def json(self):
            return [{**PUNTO,"display_name":"Monjitas 690","address":{"house_number":"690"}},
                    {"lat":-33.04,"lon":-71.6,"display_name":"Fuera"}]
    def descargar(*args, **kwargs):
        llamadas.append(kwargs)
        return Respuesta()
    monkeypatch.setattr(ubicacion.requests,"get",descargar)
    a=ubicacion.buscar("Monjitas 690","Santiago")
    b=ubicacion.buscar("  Monjitas 690  ","santiago")
    assert len(llamadas)==1
    assert a["cache"] is False and b["cache"] is True
    assert len(a["resultados"])==1
    assert a["resultados"][0]["precision"]=="Dirección con número"
    assert llamadas[0]["params"]["bounded"]==1
    assert llamadas[0]["params"]["countrycodes"]=="cl"
    assert "InfraHack2026" in llamadas[0]["headers"]["User-Agent"]


def test_limite_global_un_segundo(monkeypatch):
    pausas=[]
    class Respuesta:
        def raise_for_status(self): pass
        def json(self): return []
    monkeypatch.setattr(ubicacion.requests,"get",lambda *a,**k:Respuesta())
    monkeypatch.setattr(ubicacion.time,"time",lambda:1000.)
    monkeypatch.setattr(ubicacion.time,"sleep",lambda s:pausas.append(s))
    ubicacion.buscar("Monjitas 690","Santiago")
    ubicacion.buscar("Monjitas 691","Santiago")
    assert pausas==[1.05]


def test_fallo_busqueda_no_guarda_respuesta_como_exito(monkeypatch):
    monkeypatch.setattr(ubicacion.requests,"get",lambda *a,**k:(_ for _ in ()).throw(ubicacion.requests.Timeout()))
    with pytest.raises(ConnectionError):
        ubicacion.buscar("Monjitas 690","Santiago")
    import sqlite3
    with sqlite3.connect(ubicacion.CACHE) as db:
        assert db.execute("SELECT COUNT(*) FROM busquedas").fetchone()[0]==0
        assert db.execute("SELECT COUNT(*) FROM reloj").fetchone()[0]==1


def test_guardar_punto_nuevo_completa_ficha_y_persiste(api):
    d=api.post("/api/proyectos",json={"nombre":"Ubicación nueva"}).json()
    r=api.put(f"/api/proyectos/{d['id']}/ubicacion",json=CUERPO)
    assert r.status_code==200,r.text
    data=r.json();assert data["ubicacion"]["vigente"] is True
    assert data["resumen"]["direccion"]=="Monjitas 690"
    assert data["resumen"]["comuna"]=="Santiago"
    p=cartera.obtener(d["id"])
    assert p.ubicacion["lat"]==PUNTO["lat"]
    assert p.hilo is None


def test_no_guardar_fuera_de_comuna(api):
    d=api.post("/api/proyectos",json={"nombre":"Punto inválido"}).json()
    r=api.put(f"/api/proyectos/{d['id']}/ubicacion",json={**CUERPO,"comuna":"Ñuñoa"})
    assert r.status_code==400
    assert cartera.obtener(d["id"]).ubicacion is None


def test_cambio_direccion_deja_punto_no_vigente(api):
    d=api.post("/api/proyectos",json={"nombre":"Punto que cambia"}).json()
    api.put(f"/api/proyectos/{d['id']}/ubicacion",json=CUERPO).raise_for_status()
    r=api.patch(f"/api/proyectos/{d['id']}/ficha",json={"clave":"direccion","valor":"Otra dirección 123"})
    assert r.status_code==200,r.text
    assert r.json()["ubicacion"]["vigente"] is False


def test_coordenadas_no_cambian_estados_confirmados(api):
    api.get("/api/cartera").raise_for_status()
    antes=api.get("/api/proyectos/monjitas-690").json()
    r=api.put("/api/proyectos/monjitas-690/ubicacion",json=CUERPO)
    assert r.status_code==200,r.text
    assert r.json()["confirmada"] is True
    assert [(n["id"],n["estado"]) for n in r.json()["grafo"]["nodos"]]==[(n["id"],n["estado"]) for n in antes["grafo"]["nodos"]]
    r=api.put("/api/proyectos/monjitas-690/ubicacion",json={**CUERPO,"direccion":"Otra dirección 123"})
    assert r.status_code==409,r.text
    assert api.get("/api/proyectos/monjitas-690").json()["ubicacion"]["direccion"]==CUERPO["direccion"]


def test_proyectos_antiguos_sin_ubicacion_cargan(api):
    d=api.post("/api/proyectos",json={"nombre":"Archivo anterior"}).json()
    ruta=cartera.CARPETA/f"{d['id']}.json"
    contenido=json.loads(ruta.read_text(encoding="utf-8"));contenido.pop("ubicacion");ruta.write_text(json.dumps(contenido),encoding="utf-8")
    assert api.get(f"/api/proyectos/{d['id']}").json()["ubicacion"] is None


def test_no_borra_conflictos_al_confirmar_punto(api):
    p=cartera.crear("Dirección en conflicto")
    f=p.f;f.registrar("direccion","Monjitas 690","documento A");f.registrar("direccion","Otra dirección 123","documento B")
    p.ficha=f.a_dict();cartera.guardar(p)
    r=api.put(f"/api/proyectos/{p.id}/ubicacion",json={**CUERPO,"direccion":"Monjitas 691"})
    assert r.status_code==409,r.text
    assert cartera.obtener(p.id).f.datos["direccion"].alternativas


def test_rutas_comunas_y_error_de_busqueda(api,monkeypatch):
    assert len(api.get("/api/ubicaciones/comunas").json()["features"])==52
    r=api.post("/api/ubicaciones/buscar",json={"direccion":"Monjitas 690","comuna":"Valparaíso"})
    assert r.status_code==400
    monkeypatch.setattr(ubicacion,"buscar",lambda *a:(_ for _ in ()).throw(ConnectionError()))
    assert api.post("/api/ubicaciones/buscar",json={"direccion":"Monjitas 690","comuna":"Santiago"}).status_code==503


# ---------------------------------------------------------------- ubicación automática del agente titular
def _ficha(direccion="Monjitas 690", comuna="Santiago"):
    from proyecto.ficha import Ficha
    f = Ficha()
    f.registrar("direccion", direccion, "conversación")
    f.registrar("comuna", comuna, "conversación")
    return f


def _busqueda(*resultados):
    return lambda direccion, comuna: {"resultados": list(resultados)}


EXACTO = {**PUNTO, "nombre": "690, Monjitas, Santiago", "precision": "Dirección con número", "origen": "busqueda"}


def test_automatica_un_resultado_con_numero_se_fija_sola():
    punto = ubicacion.automatica(_ficha(), None, _busqueda(EXACTO))
    assert punto["origen"] == "agente" and punto["comuna"] == "Santiago" and punto["lat"] == PUNTO["lat"]


@pytest.mark.parametrize("resultados", [
    [],                                                                     # sin coincidencias
    [EXACTO, {**EXACTO, "lat": -33.44}],                                   # ambigua: varios resultados
    [{**EXACTO, "precision": "Referencia aproximada; confirma el punto"}],  # sin número de calle
    [{**EXACTO, "nombre": "691, Monjitas, Santiago"}],                      # otro número que el pedido
])
def test_automatica_pide_confirmar_si_hay_dudas(resultados):
    assert ubicacion.automatica(_ficha(), None, _busqueda(*resultados)) is None


def test_automatica_servicio_caido_no_decide():
    def caido(*a):
        raise ConnectionError("sin red")
    assert ubicacion.automatica(_ficha(), None, caido) is None


def test_automatica_no_pisa_un_punto_vigente_del_usuario():
    ficha = _ficha()
    mio = ubicacion.nueva("Monjitas 690", "Santiago", PUNTO["lat"], PUNTO["lon"], "mapa")
    assert ubicacion.automatica(ficha, mio, _busqueda({**EXACTO, "lat": -33.44})) is None


def test_automatica_reemplaza_un_punto_desactualizado():
    viejo = ubicacion.nueva("Monjitas 690", "Santiago", PUNTO["lat"], PUNTO["lon"], "mapa")
    ficha = _ficha("Merced 100")  # la dirección cambió: el punto ya no es vigente
    nuevo = ubicacion.automatica(ficha, viejo, _busqueda({**EXACTO, "nombre": "100, Merced, Santiago"}))
    assert nuevo and nuevo["direccion"] == "Merced 100"


def test_automatica_no_actua_con_conflicto_de_direccion():
    ficha = _ficha()
    ficha.registrar("direccion", "Otra calle 5", "documento B")
    assert ubicacion.automatica(ficha, None, _busqueda(EXACTO)) is None


def test_mensaje_del_agente_ubica_el_terreno_antes_de_confirmar(api, monkeypatch):
    monkeypatch.setattr(ubicacion, "buscar", _busqueda(EXACTO))
    pid = api.post("/api/proyectos", json={"nombre": "Auto"}).json()["id"]
    for clave, valor in (("direccion", "Monjitas 690"), ("comuna", "Santiago")):
        assert api.patch(f"/api/proyectos/{pid}/ficha", json={"clave": clave, "valor": valor}).status_code == 200
    assert api.get(f"/api/proyectos/{pid}").json()["ubicacion"] is None
    d = api.post(f"/api/proyectos/{pid}/mensaje", json={"texto": "Son 8 pisos"}).json()
    assert d["ubicacion"]["origen"] == "agente" and d["ubicacion"]["vigente"]


def test_mensaje_no_ubica_si_la_busqueda_es_ambigua(api, monkeypatch):
    monkeypatch.setattr(ubicacion, "buscar", _busqueda(EXACTO, {**EXACTO, "lat": -33.44}))
    pid = api.post("/api/proyectos", json={"nombre": "Ambigua"}).json()["id"]
    for clave, valor in (("direccion", "Monjitas 690"), ("comuna", "Santiago")):
        api.patch(f"/api/proyectos/{pid}/ficha", json={"clave": clave, "valor": valor})
    d = api.post(f"/api/proyectos/{pid}/mensaje", json={"texto": "Son 8 pisos"}).json()
    assert d["ubicacion"] is None
