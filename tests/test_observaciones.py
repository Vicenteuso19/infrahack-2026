"""Observaciones como puntos que se responden: sin resolverlas no se vuelve a enviar."""
from test_flujo_api import confirmada, evento, listos, tramites
from proyecto import observaciones as obs


def observar(api, **cuerpo):
    pid = confirmada(api)
    d = api.get(f"/api/proyectos/{pid}").json()
    nodo = listos(d)[0]
    assert evento(api, pid, nodo, "envio").status_code == 200
    return pid, nodo, evento(api, pid, nodo, "resolucion", resultado="observado", **cuerpo)


def test_observar_sin_decir_que_da_400_y_no_cambia_el_tramite(api):
    pid, nodo, r = observar(api)
    assert r.status_code == 400 and "al menos un punto" in r.json()["detail"]
    assert tramites(api.get(f"/api/proyectos/{pid}").json())[nodo]["estado"] == "esperando"


def test_puntos_con_datos_afectados_y_respuesta_en_la_carpeta(api):
    pid, nodo, r = observar(api, puntos=[
        {"texto": "Aclarar superficies", "afecta": ["superficie_construida_m2", "inventado"], "ejemplo": True},
        {"texto": "Falta plano de accesos", "ejemplo": True}])
    assert r.status_code == 200, r.text
    n = tramites(r.json())[nodo]
    o = n["observacion"]
    assert n["estado"] == "observado" and o["origen"] == "ejemplo" and (o["resueltos"], o["total"]) == (0, 2)
    [af] = o["puntos"][0]["afecta"]  # la clave inventada se descarta
    assert af["clave"] == "superficie_construida_m2" and af["valor"] == "9.000"
    resp = next(a for a in n["carpeta"]["archivos"] if a["tipo"] == "respuesta")
    assert [x["resuelto"] for x in resp["puntos"]] == [False, False]

    url = f"/api/proyectos/{pid}/observaciones/{o['id']}/puntos"
    assert api.post(f"{url}/{o['puntos'][0]['id']}", json={"resuelto": True}).status_code == 400  # sin respuesta
    assert api.post(f"{url}/nada", json={"respuesta": "x", "resuelto": True}).status_code == 404
    for x in o["puntos"][:1]:
        api.post(f"{url}/{x['id']}", json={"respuesta": "Son 9.000 m²", "resuelto": True})
    r = evento(api, pid, nodo, "envio")
    assert r.status_code == 409 and "1 punto" in r.json()["detail"]
    d = api.post(f"{url}/{o['puntos'][1]['id']}", json={"respuesta": "Se agregó", "resuelto": True}).json()
    resp = next(a for a in tramites(d)[nodo]["carpeta"]["archivos"] if a["tipo"] == "respuesta")
    assert resp["puntos"][0]["respuesta"] == "Son 9.000 m²"
    r = evento(api, pid, nodo, "envio")
    assert r.status_code == 200 and tramites(r.json())[nodo]["estado"] == "esperando"


def test_cada_tramite_ofrece_ejemplos_para_simular(api):
    d = api.get(f"/api/proyectos/{confirmada(api)}").json()
    assert all(n["ejemplos_observacion"] for n in tramites(d).values())


def test_santa_gema_trae_el_icsara_real_con_sus_puntos(api):
    api.get("/api/cartera")
    d = api.get("/api/proyectos/santa-gema").json()
    o = tramites(d)["sea"]["observacion"]
    assert o["origen"] == "real" and o["documento"] == "santa_gema_icsara_2026" and o["total"] == 7
    p13 = next(p for p in o["puntos"] if p["numero"] == "1.3")
    assert "58.572,07" in p13["texto"] and p13["pagina"] == 2
    assert p13["afecta"][0]["conflicto"] is True  # la ficha ya muestra ese conflicto de superficies
    assert any(x["id"] == o["documento"] for x in d["documentos"])


def test_observado_sin_puntos_recibe_ejemplos():
    vista = {"nodos": [{"id": "sea", "tipo": "tramite", "estado": "observado"},
                       {"id": "imiv", "tipo": "tramite", "estado": "observado"},
                       {"id": "cip", "tipo": "tramite", "estado": "en_curso"}]}
    lista = [obs.nueva("imiv", [obs.punto("Ya tiene puntos")])]
    assert obs.completar(vista, lista)
    nueva = obs.ultima(lista, "sea")
    assert nueva["origen"] == "ejemplo" and nueva["id"] == "legado-sea"
    assert obs.pendientes(lista, "sea") == len(obs.EJEMPLOS["sea"])
    assert len(lista) == 2 and obs.ultima(lista, "cip") is None  # imiv y cip no se tocan
    assert not obs.completar(vista, lista)  # la segunda vez no agrega nada
