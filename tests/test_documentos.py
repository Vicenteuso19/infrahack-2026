"""Documentos del proyecto: se guardan, se ven y nunca se sirve un archivo de fuera de su carpeta."""
import io

from pypdf import PdfWriter


def pdf_vacio(paginas=2) -> bytes:
    w = PdfWriter()
    for _ in range(paginas):
        w.add_blank_page(width=200, height=200)
    b = io.BytesIO()
    w.write(b)
    return b.getvalue()


def nuevo(api) -> str:
    return api.post("/api/proyectos", json={"nombre": "Docs"}).json()["id"]


def test_el_pdf_subido_queda_guardado_y_se_puede_ver(api, datos):
    pid = nuevo(api)
    r = api.post(f"/api/proyectos/{pid}/pdf", files={"archivo": ("memoria.pdf", pdf_vacio(), "application/pdf")})
    assert r.status_code == 200, r.text
    [doc] = r.json()["documentos"]
    assert doc["nombre"] == doc["fuente"] == "memoria.pdf" and doc["tipo"] == "fuente" and doc["nodo"] is None
    assert "archivo" not in doc  # la ruta en disco no sale a la web
    v = api.get(doc["url"])
    assert v.status_code == 200 and v.headers["content-type"] == "application/pdf"
    assert v.headers["content-disposition"].startswith("inline") and v.content.startswith(b"%PDF")
    assert list((datos / "proyectos" / pid / "archivos").glob("*.pdf"))  # en la carpeta temporal, no en data/


def test_documento_recibido_en_un_nodo_no_cambia_el_tramite(api):
    pid = nuevo(api)
    antes = api.get(f"/api/proyectos/{pid}").json()
    r = api.post(f"/api/proyectos/{pid}/nodos/sea/documentos", data={"tipo": "observacion", "nota": "ICSARA"},
                 files={"archivo": ("icsara.pdf", pdf_vacio(1), "application/pdf")})
    assert r.status_code == 200, r.text
    d = r.json()
    [doc] = d["documentos"]
    assert (doc["nodo"], doc["tipo"], doc["nota"]) == ("sea", "observacion", "ICSARA")
    assert [n["estado"] for n in d["grafo"]["nodos"]] == [n["estado"] for n in antes["grafo"]["nodos"]]
    assert d["ficha"] == antes["ficha"]


def test_documento_de_nodo_valida_nodo_tipo_y_archivo(api):
    pid = nuevo(api)
    pdf = ("a.pdf", pdf_vacio(1), "application/pdf")
    assert api.post(f"/api/proyectos/{pid}/nodos/inventado/documentos", files={"archivo": pdf}).status_code == 404
    assert api.post(f"/api/proyectos/{pid}/nodos/sea/documentos", data={"tipo": "fuente"},
                    files={"archivo": pdf}).status_code == 400
    assert api.post(f"/api/proyectos/{pid}/nodos/sea/documentos",
                    files={"archivo": ("a.pdf", b"no es pdf", "application/pdf")}).status_code == 400
    assert api.get(f"/api/proyectos/{pid}/documentos/noexiste").status_code == 404


def test_no_sirve_archivos_fuera_de_su_carpeta(api):
    from proyecto import cartera
    pid = nuevo(api)
    p = cartera.obtener(pid)
    p.documentos = [{"id": "malo", "nombre": "x.pdf", "archivo": "../../../../api/main.py", "extracto": False}]
    cartera.guardar(p)
    assert api.get(f"/api/proyectos/{pid}/documentos/malo").status_code == 404


def test_los_casos_de_ejemplo_traen_sus_extractos_del_sea(api):
    cartera = {p["id"] for p in api.get("/api/cartera").json()}
    assert "santa-gema" in cartera
    d = api.get("/api/proyectos/santa-gema").json()
    icsara = next(x for x in d["documentos"] if x["tipo"] == "observacion")
    assert icsara["nodo"] == "sea" and icsara["paginas"] == [2, 66, 69]
    # la ficha cita el mismo documento, así la cita se puede abrir en su página
    assert any(c["fuente"] and c["fuente"].startswith(icsara["fuente"]) for c in d["ficha"])
    assert api.get(icsara["url"]).content.startswith(b"%PDF")
