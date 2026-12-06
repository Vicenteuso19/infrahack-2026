"""La demo del pitch: Monjitas 690 desde cero hasta la recepción final, sin red ni LLM."""
from proyecto import demo


def estados(r):
    return {n["id"]: n["estado"] for n in r["grafo"]["nodos"] if n["tipo"] == "tramite"}


def dato(r, clave):
    return next(c for c in r["ficha"] if c["clave"] == clave)


def test_la_demo_recorre_los_8_pasos(api):
    r = api.post("/api/demo").json()
    assert r["id"] == demo.ID and r["demo"]["paso"] == 0 and all(c["valor"] is None for c in r["ficha"])
    sig = lambda: api.post(f"/api/proyectos/{demo.ID}/demo/siguiente").json()

    r = sig()  # 1. el ICE real, leído con las reglas: trae el proyecto base y la modificación
    assert dato(r, "viviendas")["fuente"].startswith("SEA · ICE Monjitas 690 2025, p.")
    assert "viviendas" in r["conflictos"]
    r = sig()  # 2. sin red, la consulta guardada de los mapas, con su fecha
    assert dato(r, "zona_tipica")["valor"] == "no" and "consultada 2026-12-06" in dato(r, "zona_tipica")["fuente"]
    assert r["ubicacion"] and r["terreno"]["zona"]["NOM"] == "Zona A"
    r = sig()  # 3. el encargado elige la modificación
    assert dato(r, "viviendas")["valor"] == "581" and not r["conflictos"] and r["puede_confirmarse"]["ok"]
    r = sig()  # 4. grafo oficial
    assert r["confirmada"] and "en_curso" in estados(r).values()
    r = sig()  # 5. respuestas: el IMIV queda observado
    assert estados(r)["imiv"] == "observado" and estados(r)["cip"] == "aprobado"
    r = sig()  # 6. IMIV corregido: el permiso queda listo
    e = estados(r)
    assert e["imiv"] == "aprobado" and e["permiso"] == "en_curso"
    assert all(e[n] == "aprobado" for n in demo.PREVIOS if n in e and e[n] not in ("descartado", "pendiente"))
    r = sig()  # 7. en la DOM
    assert estados(r)["permiso"] == "esperando"
    r = sig()  # 8. recepción final
    assert all(v in ("aprobado", "descartado") for v in estados(r).values())
    assert r["resumen"]["etapa"] == "Recepción final" and r["demo"]["terminada"]
    assert api.post(f"/api/proyectos/{demo.ID}/demo/siguiente").status_code == 409


def test_la_demo_vuelve_a_empezar_y_no_toca_otros_proyectos(api):
    original = {p["id"]: p for p in api.get("/api/cartera").json()}["monjitas-690"]
    api.post("/api/demo")
    api.post(f"/api/proyectos/{demo.ID}/demo/siguiente")
    r = api.post("/api/demo").json()
    assert r["demo"]["paso"] == 0 and len(r["mensajes"]) == 1
    assert api.post("/api/proyectos/monjitas-690/demo/siguiente").status_code == 409
    cartera = {p["id"]: p for p in api.get("/api/cartera").json()}
    assert cartera["monjitas-690"]["avance"] == original["avance"] and demo.ID in cartera
