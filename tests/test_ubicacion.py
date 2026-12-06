"""Ubicación: límites, caché, persistencia e integridad de fichas confirmadas."""
import json

import pytest

from proyecto import ubicacion, cartera

PUNTO = {"lat": -33.4369916, "lon": -70.646913}
CUERPO = {**PUNTO, "direccion": "Monjitas 690", "comuna": "Santiago", "origen": "manual"}


@pytest.fixture(autouse=True)
def cache_aislada(tmp_path, monkeypatch):
    monkeypatch.setattr(ubicacion, "CACHE", tmp_path / "geocodificacion.sqlite")


def test_solo_cuatro_comunas():
    assert {f["properties"]["comuna"] for f in ubicacion.comunas()["features"]} == {"Santiago", "Ñuñoa", "La Florida", "Pudahuel"}
    with pytest.raises(ValueError, match="piloto"):
        ubicacion.comuna("San Bernardo")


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
    assert len(api.get("/api/ubicaciones/comunas").json()["features"])==4
    r=api.post("/api/ubicaciones/buscar",json={"direccion":"Monjitas 690","comuna":"Valparaíso"})
    assert r.status_code==400
    monkeypatch.setattr(ubicacion,"buscar",lambda *a:(_ for _ in ()).throw(ConnectionError()))
    assert api.post("/api/ubicaciones/buscar",json={"direccion":"Monjitas 690","comuna":"Santiago"}).status_code==503
