"""API de la demo: cartera, ficha del proyecto y grafo de trámites.

Correr con:  .venv/Scripts/python -m uvicorn api.main:app --reload --port 8000
"""
import functools
import sys
import threading
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
load_dotenv(RAIZ / ".env")

from croma_infra import CromaError  # noqa: E402
from proyecto import cartera, enlaces, motor, predio  # noqa: E402
from proyecto.extraccion import Fragmento, leer_pdf, llm_configurado  # noqa: E402
from proyecto.ficha import CAMPOS, FUENTE_ARQUITECTO, PRIORIDAD, convertir  # noqa: E402
from proyecto.organismos import deducidos  # noqa: E402
from proyecto.titular import mostrar, responder, respuesta_directa  # noqa: E402

app = FastAPI(title="InfraHack 2026 · Gestor de trámites")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def _proyecto(id: str) -> cartera.Proyecto:
    try:
        return cartera.obtener(id)
    except KeyError:
        raise HTTPException(404, f"No existe el proyecto {id}")
    except ValueError as error:
        raise HTTPException(500, str(error))


def _editable(p: cartera.Proyecto) -> None:
    """Con la ficha confirmada y los trámites en curso, la ficha no se toca."""
    if p.hilo:
        raise HTTPException(409, "La ficha ya está confirmada y los trámites están en curso.")


# Un candado por proyecto: dos clics seguidos no se pisan al leer, cambiar y guardar el mismo archivo.
_candados: dict[str, threading.RLock] = {}
_guardia = threading.Lock()


def exclusivo(f):
    @functools.wraps(f)
    def interior(*args, **kwargs):
        with _guardia:
            candado = _candados.setdefault(kwargs["id"], threading.RLock())
        with candado:
            return f(*args, **kwargs)
    return interior


def detalle(p: cartera.Proyecto) -> dict:
    ficha = p.f
    orq = p.orquestador()
    aviso = ("Este proyecto perdió el historial de sus trámites. Reinicia el proyecto para volver a empezar."
             if orq and not orq.existe() else None)
    ok, motivo = ficha.puede_confirmarse()
    if ok and not ficha.confirmada and motor.indecisos(ficha):
        ok, motivo = False, "Falta decidir si aplica: " + ", ".join(motor.indecisos(ficha))
    campos = []
    deduc = deducidos(ficha)
    for c in PRIORIDAD:
        d = ficha.datos.get(c)
        if d is None and c in deduc:
            v, origen = deduc[c]
            campos.append({
                "clave": c, "etiqueta": CAMPOS[c].etiqueta, "unidad": CAMPOS[c].unidad, "grupo": CAMPOS[c].grupo,
                "tipo": CAMPOS[c].tipo.__name__, "pregunta": CAMPOS[c].pregunta,
                "valor": mostrar(v), "fuente": origen, "cita": None, "alternativas": [], "deducido": True,
            })
            continue
        campos.append({
            "clave": c, "etiqueta": CAMPOS[c].etiqueta, "unidad": CAMPOS[c].unidad, "grupo": CAMPOS[c].grupo,
            "tipo": CAMPOS[c].tipo.__name__, "pregunta": CAMPOS[c].pregunta,
            "valor": mostrar(d.valor) if d else None, "fuente": d.fuente if d else None, "cita": d.cita if d else None,
            "alternativas": [{"valor": mostrar(a.valor), "fuente": a.fuente, "cita": a.cita} for a in d.alternativas] if d else [],
        })
    return {"id": p.id, "nombre": p.nombre, "confirmada": ficha.confirmada,
            "puede_confirmarse": {"ok": ok, "motivo": motivo}, "ficha": campos,
            "conflictos": ficha.conflictos(), "mensajes": p.mensajes, "llm": llm_configurado(),
            "predio": predio.contraste(ficha, p.predio), "croma": predio.croma_configurado(),
            "firecrawl": enlaces.firecrawl_configurado(),
            "aviso": aviso, "resumen": cartera.resumen(p), "grafo": motor.vista(ficha, orq)}


# ---------------------------------------------------------------- cartera
@app.get("/api/cartera")
def ver_cartera():
    return [cartera.resumen(p) for p in cartera.listar()]


class Nuevo(BaseModel):
    nombre: str


@app.post("/api/proyectos")
def crear(n: Nuevo):
    return detalle(cartera.crear(n.nombre.strip() or "Proyecto sin nombre"))


@app.post("/api/cartera/reiniciar")
def reiniciar():
    """Vuelve la cartera a los cinco proyectos reales de ejemplo."""
    cartera.vaciar()
    cartera.sembrar(forzar=True)
    return ver_cartera()


# ---------------------------------------------------------------- proyecto y ficha
@app.get("/api/proyectos/{id}")
def ver(id: str):
    return detalle(_proyecto(id))


class Mensaje(BaseModel):
    texto: str


@app.post("/api/proyectos/{id}/mensaje")
@exclusivo
def mensaje(id: str, m: Mensaje):
    p = _proyecto(id)
    _editable(p)
    ficha = p.f
    fragmentos, lecturas = _con_links(m.texto)
    if fragmentos:
        respuesta = responder(ficha, fragmentos, m.texto, p.mensajes)
    else:
        respuesta = {"rol": "assistant",
                     "texto": "No pude leer el documento del link. Cuéntame los datos por aquí o sube el PDF."}
    if lecturas:
        respuesta["lecturas"] = lecturas
    p.ficha = ficha.a_dict()
    p.mensajes += [{"rol": "user", "texto": m.texto}, respuesta]
    return detalle(cartera.guardar(p))


class Respuesta(BaseModel):
    clave: str
    valor: bool


@app.post("/api/proyectos/{id}/respuesta")
@exclusivo
def respuesta_rapida(id: str, r: Respuesta):
    """Botones Sí/No de las preguntas del agente titular."""
    if r.clave not in CAMPOS or CAMPOS[r.clave].tipo is not bool:
        raise HTTPException(400, "solo se responden con botón las preguntas de sí o no")
    p = _proyecto(id)
    _editable(p)
    ficha = p.f
    pregunta = CAMPOS[r.clave].pregunta
    texto = "Sí" if r.valor else "No"
    respuesta = responder(ficha, [], f"{pregunta} → {texto}", p.mensajes,
                          [respuesta_directa(r.clave, r.valor, pregunta)])
    p.ficha = ficha.a_dict()
    p.mensajes += [{"rol": "user", "texto": texto, "sobre": pregunta}, respuesta]
    return detalle(cartera.guardar(p))


MAX_LINKS = 2


def _con_links(texto: str) -> tuple[list[Fragmento], list[str]]:
    """Fragmentos del mensaje: lo escrito más el texto de cada link (Firecrawl o descarga directa).

    Devuelve también una línea por link que dice qué se leyó y cómo.
    """
    escrito = enlaces.sin_links(texto)
    fragmentos = [Fragmento(escrito, "conversación")] if escrito else []
    lineas = []
    urls = enlaces.links(texto)
    for url in urls[:MAX_LINKS]:
        try:
            lectura = enlaces.leer(url)
        except enlaces.LinkError as error:
            lineas.append(f"🔗 No pude leer {url}: {error}")
            continue
        fragmentos += lectura.fragmentos
        n = len(lectura.fragmentos)
        por_pagina = any(", p. " in f.fuente for f in lectura.fragmentos)
        detalle_lectura = f"{n} página{'s' if n != 1 else ''}" if por_pagina else "texto de la página"
        lineas.append(f"🔗 Leí **{lectura.nombre}** con {lectura.metodo} ({detalle_lectura})."
                      + (f" {lectura.aviso}" if lectura.aviso else ""))
    if len(urls) > MAX_LINKS:
        lineas.append(f"🔗 Leo hasta {MAX_LINKS} links por mensaje; el resto no lo abrí.")
    return fragmentos, lineas


MAX_PDF = 20 * 1024 * 1024  # 20 MB


@app.post("/api/proyectos/{id}/pdf")
@exclusivo
def pdf(id: str, archivo: UploadFile = File(...)):
    p = _proyecto(id)
    _editable(p)
    nombre = archivo.filename or "documento.pdf"
    if not (nombre.lower().endswith(".pdf") or archivo.content_type == "application/pdf"):
        raise HTTPException(400, "Solo se leen archivos PDF.")
    archivo.file.seek(0, 2)
    if archivo.file.tell() > MAX_PDF:
        raise HTTPException(400, "El PDF pesa más de 20 MB.")
    archivo.file.seek(0)
    ficha = p.f
    try:
        fragmentos = leer_pdf(archivo.file, nombre)
    except Exception:
        raise HTTPException(400, f"No pude leer {nombre}: no parece un PDF válido.")
    if fragmentos:
        respuesta = responder(ficha, fragmentos, f"Subí el documento {nombre}. Revísalo.", p.mensajes)
    else:
        respuesta = {"rol": "assistant",
                     "texto": f"{nombre} no tiene texto legible (¿es un escaneo?). Cuéntame los datos por aquí."}
    p.ficha = ficha.a_dict()
    p.mensajes += [{"rol": "user", "texto": f"📄 Subí {nombre}"}, respuesta]
    return detalle(cartera.guardar(p))


class Edicion(BaseModel):
    clave: str
    valor: str


@app.patch("/api/proyectos/{id}/ficha")
@exclusivo
def editar(id: str, e: Edicion):
    p = _proyecto(id)
    _editable(p)
    if e.clave not in CAMPOS:
        raise HTTPException(400, f"Campo desconocido: {e.clave}")
    try:
        convertir(e.clave, e.valor)
    except ValueError:
        raise HTTPException(400, f"«{e.valor}» no es válido para {CAMPOS[e.clave].etiqueta}")
    ficha = p.f
    ficha.registrar(e.clave, e.valor, FUENTE_ARQUITECTO)
    p.ficha = ficha.a_dict()
    return detalle(cartera.guardar(p))


class Resolucion(BaseModel):
    clave: str
    indice: int


@app.post("/api/proyectos/{id}/conflicto")
@exclusivo
def conflicto(id: str, r: Resolucion):
    p = _proyecto(id)
    _editable(p)
    ficha = p.f
    dato = ficha.datos.get(r.clave)
    if dato is None or not dato.alternativas:
        raise HTTPException(400, f"«{r.clave}» no tiene un conflicto por resolver.")
    if not 0 <= r.indice <= len(dato.alternativas):
        raise HTTPException(400, "Esa opción no existe.")
    ficha.resolver(r.clave, r.indice)
    p.ficha = ficha.a_dict()
    return detalle(cartera.guardar(p))


@app.post("/api/proyectos/{id}/confirmar")
@exclusivo
def confirmar(id: str):
    p = _proyecto(id)
    if p.hilo:
        return detalle(p)
    try:
        return detalle(cartera.confirmar(p))
    except ValueError as error:
        raise HTTPException(400, str(error))


# ---------------------------------------------------------------- predio en el SII (Croma)
_ERRORES_CROMA = {
    "authentication": "Croma rechazó la clave. Revisa CROMA_API_KEY en el .env.",
    "forbidden": "La clave de Croma no tiene acceso a SII Mapas.",
    "credits_exhausted": "La cuenta de Croma no tiene créditos.",
    "rate_limit": "Demasiadas consultas seguidas a Croma. Espera un momento.",
    "upstream": "Croma o el SII no respondieron. Intenta de nuevo en un rato.",
    "network": "No hay conexión con Croma.",
    "pending_job": "Croma dejó la consulta en cola. Intenta de nuevo en un rato.",
}


@app.post("/api/proyectos/{id}/predio")
@exclusivo
def consultar_predio(id: str):
    """Consulta el predio en el SII. Solo lee: no cambia la ficha ni los trámites."""
    p = _proyecto(id)
    ficha = p.f
    try:
        evidencia = predio.consultar(ficha.valor("comuna"), ficha.valor("rol_sii"))
    except ValueError as error:
        raise HTTPException(400, str(error))
    except CromaError as error:
        raise HTTPException(502, _ERRORES_CROMA.get(error.kind, f"Croma respondió con un error ({error.kind})."))
    p = _proyecto(id)  # la consulta pudo tardar: se guarda sobre la versión más reciente
    p.predio = evidencia
    return detalle(cartera.guardar(p))


class Uso(BaseModel):
    clave: str


@app.post("/api/proyectos/{id}/predio/usar")
@exclusivo
def usar_predio(id: str, u: Uso):
    """Agrega a la ficha un dato del SII; si no calza con el actual, queda como conflicto."""
    p = _proyecto(id)
    _editable(p)
    ficha = p.f
    try:
        predio.usar(ficha, p.predio, u.clave)
    except ValueError as error:
        raise HTTPException(400, str(error))
    p.ficha = ficha.a_dict()
    return detalle(cartera.guardar(p))


# ---------------------------------------------------------------- trámites
class Evento(BaseModel):
    tipo: str  # "envio" (el encargado aprueba la propuesta) o "resolucion" (responde el organismo)
    resultado: str | None = None  # "aprobado" u "observado"
    nota: str | None = None


@app.post("/api/proyectos/{id}/nodos/{nodo}")
@exclusivo
def evento(id: str, nodo: str, ev: Evento):
    p = _proyecto(id)
    o = p.orquestador()
    if o is None:
        raise HTTPException(409, "Confirma la ficha antes de mover los trámites.")
    if not o.existe():
        raise HTTPException(409, "Este proyecto perdió el historial de sus trámites. Reinicia el proyecto.")
    if ev.tipo not in ("envio", "resolucion"):
        raise HTTPException(400, "tipo debe ser envio o resolucion")
    if ev.tipo == "resolucion" and ev.resultado not in ("aprobado", "observado"):
        raise HTTPException(400, "resultado debe ser aprobado u observado")
    try:
        o.responder(nodo, ev.tipo, **({"resultado": ev.resultado, "nota": ev.nota} if ev.tipo == "resolucion" else {}))
    except ValueError as error:
        raise HTTPException(409, str(error))
    return detalle(cartera.guardar(p))


@app.get("/api/orquestador/mermaid")
def mermaid():
    """Estructura del orquestador LangGraph (despachar → agentes → esperar)."""
    return {"mermaid": motor._app().get_graph().draw_mermaid()}
