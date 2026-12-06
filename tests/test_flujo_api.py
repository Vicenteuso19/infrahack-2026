"""Integridad del flujo por la API: crear → llenar la ficha → confirmar → trámites → terminado.

Cada prueba usa carpetas temporales (ver conftest.py): no toca los datos reales.
"""
import io

import pytest

ID_MALO = "..%5Cdata"


def nuevo(api, nombre="Edificio de prueba") -> str:
    return api.post("/api/proyectos", json={"nombre": nombre}).json()["id"]


def editar(api, pid, **campos):
    for clave, valor in campos.items():
        r = api.patch(f"/api/proyectos/{pid}/ficha", json={"clave": clave, "valor": str(valor)})
        assert r.status_code == 200, (clave, r.text)


def ficha_lista(api, pid):
    """Datos mínimos y decisiones de terreno tomadas, para que no quede nada sin decidir."""
    editar(api, pid, direccion="Monjitas 690", comuna="Santiago", viviendas=120, pisos=8, uso="residencial",
           estacionamientos=80, superficie_construida_m2=9000, superficie_terreno_m2=1800, rol_sii="123-45", flujo_hora_punta_veh=90,
           zona_tipica="no", intersecta_cauce="no", abre_vias="no", zona_saturada="si")


def confirmada(api) -> str:
    pid = nuevo(api)
    ficha_lista(api, pid)
    r = api.post(f"/api/proyectos/{pid}/confirmar")
    assert r.status_code == 200, r.text
    assert r.json()["confirmada"]
    return pid


def tramites(d):
    return {n["id"]: n for n in d["grafo"]["nodos"] if n["tipo"] == "tramite"}


def activos(d):
    return {k: n for k, n in tramites(d).items() if n["aplica"] is True}


def evento(api, pid, nodo, tipo, **datos):
    return api.post(f"/api/proyectos/{pid}/nodos/{nodo}", json={"tipo": tipo, **datos})


def listos(d):
    return [k for k, n in activos(d).items() if n["estado"] in ("en_curso", "observado")]


def terminar(api, pid):
    """Envía y aprueba cada trámite que va quedando listo, hasta que no queda ninguno."""
    d = api.get(f"/api/proyectos/{pid}").json()
    for _ in range(40):
        pendientes = listos(d)
        if not pendientes:
            return d
        nodo = pendientes[0]
        assert evento(api, pid, nodo, "envio").status_code == 200
        r = evento(api, pid, nodo, "resolucion", resultado="aprobado")
        assert r.status_code == 200, r.text
        d = r.json()
    raise AssertionError("el flujo no termina")


# ------------------------------------------------------------------ ciclo feliz
def test_ciclo_completo_hasta_aprobar_todo(api):
    pid = confirmada(api)
    d = terminar(api, pid)
    estados = {k: n["estado"] for k, n in activos(d).items()}
    assert estados and set(estados.values()) == {"aprobado"}, estados
    assert d["resumen"]["conteo"].get("aprobado", 0) == len(estados)


def test_observado_vuelve_y_se_reenvia(api):
    pid = confirmada(api)
    d = api.get(f"/api/proyectos/{pid}").json()
    nodo = listos(d)[0]
    assert evento(api, pid, nodo, "envio").status_code == 200
    d = evento(api, pid, nodo, "resolucion", resultado="observado", nota="Falta un plano").json()
    assert tramites(d)[nodo]["estado"] == "observado"
    assert "Falta un plano" in " ".join(tramites(d)[nodo]["observaciones"])
    # no se reenvía con puntos de la observación sin resolver
    assert evento(api, pid, nodo, "envio").status_code == 409
    o = tramites(d)[nodo]["observacion"]
    r = api.post(f"/api/proyectos/{pid}/observaciones/{o['id']}/puntos/{o['puntos'][0]['id']}",
                 json={"respuesta": "Se agregó el plano", "resuelto": True})
    assert r.status_code == 200, r.text
    # resuelta, el estado «observado» que ve la interfaz ofrece reenviar: tiene que funcionar
    r = evento(api, pid, nodo, "envio")
    assert r.status_code == 200, r.text
    assert tramites(r.json())[nodo]["estado"] == "esperando"
    r = evento(api, pid, nodo, "resolucion", resultado="aprobado")
    assert tramites(r.json())[nodo]["estado"] == "aprobado"


# ------------------------------------------------------------------ ficha congelada
def test_confirmar_sin_decidir_trámites_da_400(api):
    pid = nuevo(api)
    editar(api, pid, direccion="Monjitas 690", comuna="Santiago", viviendas=120)
    r = api.post(f"/api/proyectos/{pid}/confirmar")
    assert r.status_code == 400
    assert "decidir" in r.json()["detail"]


@pytest.mark.parametrize("ruta,metodo,cuerpo", [
    ("conflicto", "post", {"json": {"clave": "viviendas", "indice": 0}}),
    ("ficha", "patch", {"json": {"clave": "viviendas", "valor": "200"}}),
])
def test_ficha_confirmada_no_se_toca(api, ruta, metodo, cuerpo):
    pid = confirmada(api)
    antes = api.get(f"/api/proyectos/{pid}").json()
    r = getattr(api, metodo)(f"/api/proyectos/{pid}/{ruta}", **cuerpo)
    assert r.status_code == 409, (ruta, r.status_code, r.text)
    despues = api.get(f"/api/proyectos/{pid}").json()
    assert despues["confirmada"] and despues["ficha"] == antes["ficha"]
    assert despues["grafo"]["nodos"] == antes["grafo"]["nodos"]
    assert despues["mensajes"] == antes["mensajes"]



@pytest.mark.parametrize("ruta,cuerpo", [
    ("mensaje", {"json": {"texto": "ahora son 200 viviendas"}}),
    ("respuesta", {"json": {"clave": "abre_vias", "valor": True}}),
])
def test_con_la_ficha_confirmada_el_chat_sigue_sin_cambiar_lo_confirmado(api, ruta, cuerpo):
    pid = confirmada(api)
    antes = api.get(f"/api/proyectos/{pid}").json()
    r = api.post(f"/api/proyectos/{pid}/{ruta}", **cuerpo)
    assert r.status_code == 200, r.text
    despues = r.json()
    assert despues["confirmada"] and despues["ficha"] == antes["ficha"]
    assert despues["grafo"]["nodos"] == antes["grafo"]["nodos"]
    assert len(despues["mensajes"]) == len(antes["mensajes"]) + 2
    assert despues["mensajes"][-1]["no_aplicados"], "el agente dice qué no anotó"


def test_con_la_ficha_confirmada_el_chat_completa_un_dato_vacio(api):
    pid = nuevo(api)
    editar(api, pid, direccion="Monjitas 690", comuna="Santiago", viviendas=120, pisos=8, uso="residencial",
           estacionamientos=80, superficie_construida_m2=9000, superficie_terreno_m2=1800, flujo_hora_punta_veh=90,
           zona_tipica="no", intersecta_cauce="no", abre_vias="no", zona_saturada="si")
    assert api.post(f"/api/proyectos/{pid}/confirmar").status_code == 200
    antes = api.get(f"/api/proyectos/{pid}").json()
    d = api.post(f"/api/proyectos/{pid}/mensaje", json={"texto": "Rol SII: 123-45"}).json()
    rol = next(c for c in d["ficha"] if c["clave"] == "rol_sii")
    assert rol["valor"] == "123-45" and d["confirmada"]
    assert d["grafo"]["nodos"] != [] and [n["id"] for n in d["grafo"]["nodos"]] == [n["id"] for n in antes["grafo"]["nodos"]]


def test_registrar_el_mismo_valor_no_desconfirma():
    from proyecto.ficha import Ficha
    f = Ficha()
    f.registrar("viviendas", 120, "memoria.pdf, p. 2")
    f.registrar("direccion", "Monjitas 690", "memoria.pdf, p. 2")
    f.registrar("comuna", "Santiago", "memoria.pdf, p. 2")
    f.confirmar()
    assert f.registrar("viviendas", "120", "otro.pdf, p. 5")
    assert f.confirmada and not f.datos["viviendas"].alternativas


# ------------------------------------------------------------------ entradas malas
def test_conflicto_con_clave_o_indice_malos_da_400(api):
    pid = nuevo(api)
    api.post(f"/api/proyectos/{pid}/mensaje", json={"texto": "Edificio de 8 pisos"})
    api.post(f"/api/proyectos/{pid}/mensaje", json={"texto": "Edificio de 10 pisos"})
    d = api.get(f"/api/proyectos/{pid}").json()
    assert "pisos" in d["conflictos"]
    assert api.post(f"/api/proyectos/{pid}/conflicto", json={"clave": "no_existe", "indice": 0}).status_code == 400
    assert api.post(f"/api/proyectos/{pid}/conflicto", json={"clave": "pisos", "indice": 9}).status_code == 400
    assert api.post(f"/api/proyectos/{pid}/conflicto", json={"clave": "pisos", "indice": -1}).status_code == 400
    assert api.post(f"/api/proyectos/{pid}/conflicto", json={"clave": "viviendas", "indice": 0}).status_code == 400
    assert api.post(f"/api/proyectos/{pid}/conflicto", json={"clave": "pisos", "indice": 1}).status_code == 200


def test_pdf_roto_o_que_no_es_pdf_da_400(api):
    pid = nuevo(api)
    r = api.post(f"/api/proyectos/{pid}/pdf", files={"archivo": ("a.pdf", b"esto no es un pdf", "application/pdf")})
    assert r.status_code == 400 and "PDF" in r.json()["detail"]
    r = api.post(f"/api/proyectos/{pid}/pdf", files={"archivo": ("a.txt", b"hola", "text/plain")})
    assert r.status_code == 400


def test_resultado_invalido_da_400(api):
    pid = confirmada(api)
    nodo = listos(api.get(f"/api/proyectos/{pid}").json())[0]
    assert evento(api, pid, nodo, "envio").status_code == 200
    for malo in (None, "aprobdo", ""):
        datos = {} if malo is None else {"resultado": malo}
        assert evento(api, pid, nodo, "resolucion", **datos).status_code == 400
    d = api.get(f"/api/proyectos/{pid}").json()
    assert tramites(d)[nodo]["estado"] == "esperando"


@pytest.mark.parametrize("id", [ID_MALO, "no-existe", "a%2Fb", "..", "A_B"])
def test_proyecto_inexistente_o_id_peligroso_da_404(api, id):
    assert api.get(f"/api/proyectos/{id}").status_code == 404


def test_evento_sin_confirmar_da_409(api):
    pid = nuevo(api)
    assert evento(api, pid, "cip", "envio").status_code == 409


# ------------------------------------------------------------------ reiniciar y desincronización
def hilos_en_sqlite(datos):
    import sqlite3
    ruta = datos / "orquestador.sqlite"
    if not ruta.exists():
        return set()
    c = sqlite3.connect(ruta)
    try:
        return {f for (f,) in c.execute("select distinct thread_id from checkpoints")}
    except sqlite3.OperationalError:
        return set()
    finally:
        c.close()


def test_reiniciar_deja_5_proyectos_sin_hilos_huerfanos(api, datos):
    assert len(api.get("/api/cartera").json()) == 5
    api.post("/api/cartera/reiniciar")
    primeros = hilos_en_sqlite(datos)
    assert primeros
    cartera = api.post("/api/cartera/reiniciar").json()
    assert len(cartera) == 5
    nuevos = {api.get(f"/api/proyectos/{p['id']}").json() for p in []} or hilos_en_sqlite(datos)
    assert not (primeros & nuevos), "quedaron hilos de la cartera anterior"


def test_hilo_perdido_se_informa_sin_500(api, datos):
    from proyecto import motor
    pid = confirmada(api)
    motor._app().checkpointer.delete_thread(next(iter(hilos_en_sqlite(datos))))
    d = api.get(f"/api/proyectos/{pid}")
    assert d.status_code == 200
    assert d.json()["aviso"] and "historial" in d.json()["aviso"]
    r = evento(api, pid, "cip", "envio")
    assert r.status_code == 409 and "historial" in r.json()["detail"]


def test_los_datos_de_prueba_no_tocan_los_reales(api, datos):
    from proyecto import cartera, motor
    assert str(cartera.CARPETA).startswith(str(datos)) and str(motor.BD).startswith(str(datos))


def test_no_se_envia_con_campos_faltantes_y_se_completan_con_la_ficha_confirmada(api):
    pid = nuevo(api)
    editar(api, pid, direccion="Monjitas 690", comuna="Santiago", viviendas=120, pisos=8, uso="residencial",
           estacionamientos=80, superficie_construida_m2=9000, superficie_terreno_m2=1800, flujo_hora_punta_veh=90,
           zona_tipica="no", intersecta_cauce="no", abre_vias="no", zona_saturada="si")
    assert api.post(f"/api/proyectos/{pid}/confirmar").status_code == 200
    d = api.get(f"/api/proyectos/{pid}").json()
    assert "Rol SII" in tramites(d)["cip"]["carpeta"]["faltan"]
    r = evento(api, pid, "cip", "envio")
    assert r.status_code == 409 and "Rol SII" in r.json()["detail"]
    # el dato vacío se puede completar; uno que ya tiene valor, no
    assert api.patch(f"/api/proyectos/{pid}/ficha", json={"clave": "rol_sii", "valor": "123-45"}).status_code == 200
    assert api.patch(f"/api/proyectos/{pid}/ficha", json={"clave": "viviendas", "valor": "999"}).status_code == 409
    assert evento(api, pid, "cip", "envio").status_code == 200



# ------------------------------------------------------------------ completar lo que falta para decidir
def _confirmada_sin_zona_tipica(api) -> str:
    """Confirmado sin decidir la zona típica, como los proyectos de ejemplo (confirmar sin exigir_decisiones)."""
    from proyecto import cartera
    pid = confirmada(api)
    p = cartera.obtener(pid)
    ficha = p.f
    ficha.datos.pop("zona_tipica")
    p.ficha = ficha.a_dict()
    cartera.guardar(p)
    return pid


def test_tramite_sin_decidir_dice_que_dato_falta(api):
    pid = _confirmada_sin_zona_tipica(api)
    cmn = tramites(api.get(f"/api/proyectos/{pid}").json())["cmn"]
    assert cmn["estado"] == "falta_dato"
    assert cmn["falta_para_decidir"] == [{"clave": "zona_tipica", "etiqueta": "En zona típica o monumento"}]


def test_completar_el_dato_que_descarta_el_tramite_se_puede(api):
    pid = _confirmada_sin_zona_tipica(api)
    r = api.patch(f"/api/proyectos/{pid}/ficha", json={"clave": "zona_tipica", "valor": "no"})
    assert r.status_code == 200, r.text
    assert r.json()["confirmada"] and tramites(r.json())["cmn"]["estado"] == "descartado"


def test_completar_el_dato_que_suma_un_tramite_explica_por_que_no(api):
    pid = _confirmada_sin_zona_tipica(api)
    r = api.patch(f"/api/proyectos/{pid}/ficha", json={"clave": "zona_tipica", "valor": "sí"})
    assert r.status_code == 409
    assert "aplica" in r.json()["detail"] and "reiniciar" in r.json()["detail"]
