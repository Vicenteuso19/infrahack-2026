"""API de la demo: cartera, ficha del proyecto y grafo de trámites.

Correr con:  .venv/Scripts/python -m uvicorn api.main:app --reload --port 8000
"""
import functools
import io
import sqlite3
import sys
import threading
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
load_dotenv(RAIZ / ".env")

from croma_infra import CromaError  # noqa: E402
from proyecto import carpeta, cartera, documentos, enlaces, motor, observaciones, predio, ubicacion  # noqa: E402
from proyecto.extraccion import Fragmento, leer_pdf, llm_configurado  # noqa: E402
from proyecto.ficha import CAMPOS, FUENTE_ARQUITECTO, PRIORIDAD, convertir  # noqa: E402
from proyecto.organismos import deducidos  # noqa: E402
from proyecto.plantilla import cargar as plantilla  # noqa: E402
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


def _editable(p: cartera.Proyecto, clave: str | None = None) -> None:
    """Con la ficha confirmada y los trámites en curso, la ficha no se toca. Solo se puede completar
    un dato que está vacío (clave): llenarlo no cambia nada de lo que ya se aprobó."""
    vacio = clave and clave not in p.f.datos and clave not in deducidos(p.f)
    if p.hilo and not vacio:
        raise HTTPException(409, "La ficha ya está confirmada y los trámites están en curso: "
                                 "solo se pueden completar los datos que faltan.")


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
    vista = motor.vista(ficha, orq)
    if observaciones.completar(vista, p.observaciones):  # observados sin puntos, de antes de los puntos
        cartera.guardar(p)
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
            "ubicacion": ubicacion.publico(ficha, p.ubicacion),
            "firecrawl": enlaces.firecrawl_configurado(),
            "aviso": aviso, "resumen": cartera.resumen(p), "grafo": observaciones.anotar(vista, p.observaciones, ficha),
            "documentos": [documentos.publico(p.id, d) for d in p.documentos]}


# ---------------------------------------------------------------- cartera
@app.get("/api/ubicaciones/comunas")
def comunas_piloto():
    return ubicacion.comunas()


class BusquedaUbicacion(BaseModel):
    direccion: str
    comuna: str


@app.post("/api/ubicaciones/buscar")
def buscar_ubicacion(b: BusquedaUbicacion):
    try:
        return ubicacion.buscar(b.direccion, b.comuna)
    except ValueError as error:
        raise HTTPException(400, str(error))
    except (ConnectionError, sqlite3.Error) as error:
        raise HTTPException(503, "La búsqueda no está disponible. Usa el mapa o las coordenadas.") from error


class PuntoUbicacion(BusquedaUbicacion):
    lat: float
    lon: float
    origen: str = "manual"


@app.put("/api/proyectos/{id}/ubicacion")
@exclusivo
def guardar_ubicacion(id: str, u: PuntoUbicacion):
    p = _proyecto(id)
    try:
        punto = ubicacion.nueva(u.direccion, u.comuna, u.lat, u.lon, u.origen)
    except ValueError as error:
        raise HTTPException(400, str(error))
    ficha = p.f
    antes = (motor.aplicables(ficha), motor.indecisos(ficha))
    confirmada = ficha.confirmada
    if any(ficha.datos.get(c) and ficha.datos[c].alternativas for c in ("direccion", "comuna")):
        raise HTTPException(409, "Resuelve los conflictos de dirección y comuna en la ficha antes de confirmar el punto.")
    for clave, valor in (("direccion", punto["direccion"]), ("comuna", punto["comuna"])):
        if ubicacion.plano(str(ficha.valor(clave) or "")) != ubicacion.plano(valor):
            _editable(p, clave)
            ficha.datos.pop(clave, None)
            ficha.registrar(clave, valor, FUENTE_ARQUITECTO, "Confirmado junto al punto del mapa")
    if p.hilo:
        ficha.confirmada = confirmada
        if (motor.aplicables(ficha), motor.indecisos(ficha)) != antes:
            raise HTTPException(409, "La ubicación propuesta cambia qué trámites aplican. Revisa la ficha antes de continuar.")
    p.ubicacion = punto
    p.ficha = ficha.a_dict()
    return detalle(cartera.guardar(p))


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


def _modo_chat(p: cartera.Proyecto) -> dict:
    """Con el grafo oficial, el chat sigue: solo completa datos vacíos y conoce el avance de los trámites."""
    if not p.hilo:
        return {}
    vista = motor.vista(p.f, p.orquestador())
    avance = [{"tramite": n["nombre"], "organismo": n["organismo"], "estado": n["estado"],
               "observaciones_pendientes": [x["texto"] for x in (observaciones.ultima(p.observaciones, n["id"]) or {}).get("puntos", [])
                                            if not x["resuelto"]],
               "falta_en_la_solicitud": (n.get("carpeta") or {}).get("faltan", [])}
              for n in vista["nodos"] if n["tipo"] == "tramite" and n.get("aplica") is True]
    return {"confirmada": True, "contexto": {"tramites": avance}}


@app.post("/api/proyectos/{id}/mensaje")
@exclusivo
def mensaje(id: str, m: Mensaje):
    p = _proyecto(id)
    ficha = p.f
    fragmentos, lecturas = _con_links(m.texto)
    if fragmentos or p.hilo:
        respuesta = responder(ficha, fragmentos, m.texto, p.mensajes, **_modo_chat(p))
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
    ficha = p.f
    pregunta = CAMPOS[r.clave].pregunta
    texto = "Sí" if r.valor else "No"
    respuesta = responder(ficha, [], f"{pregunta} → {texto}", p.mensajes,
                          [respuesta_directa(r.clave, r.valor, pregunta)], **_modo_chat(p))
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
    nombre = archivo.filename or "documento.pdf"
    if not (nombre.lower().endswith(".pdf") or archivo.content_type == "application/pdf"):
        raise HTTPException(400, "Solo se leen archivos PDF.")
    contenido, fragmentos = _leer_subida(archivo, nombre)
    ficha = p.f
    p.documentos.append(documentos.nuevo(nombre, documentos.guardar(cartera.CARPETA / p.id, contenido), "fuente"))
    if fragmentos:
        respuesta = responder(ficha, fragmentos, f"Subí el documento {nombre}. Revísalo.", p.mensajes, **_modo_chat(p))
    else:
        respuesta = {"rol": "assistant",
                     "texto": f"{nombre} no tiene texto legible (¿es un escaneo?). Cuéntame los datos por aquí."}
    p.ficha = ficha.a_dict()
    p.mensajes += [{"rol": "user", "texto": f"📄 Subí {nombre}"}, respuesta]
    return detalle(cartera.guardar(p))


def _leer_subida(archivo: UploadFile, nombre: str) -> tuple[bytes, list[Fragmento]]:
    """Bytes y páginas con texto de un PDF subido; 400 si pesa demasiado o no es un PDF."""
    contenido = archivo.file.read(MAX_PDF + 1)
    if len(contenido) > MAX_PDF:
        raise HTTPException(400, "El PDF pesa más de 20 MB.")
    try:
        return contenido, leer_pdf(io.BytesIO(contenido), nombre)
    except Exception:
        raise HTTPException(400, f"No pude leer {nombre}: no parece un PDF válido.")


@app.get("/api/proyectos/{id}/documentos/{doc}")
def ver_documento(id: str, doc: str):
    """El PDF, para verlo en el navegador (se abre en la página con #page=N)."""
    d = next((x for x in _proyecto(id).documentos if x["id"] == doc), None)
    if d is None:
        raise HTTPException(404, "Ese documento no existe en el proyecto.")
    try:
        ruta = documentos.ruta(d, cartera.CARPETA / id)
    except ValueError as error:
        raise HTTPException(404, str(error))
    return FileResponse(ruta, media_type="application/pdf", filename=d["nombre"], content_disposition_type="inline")


@app.post("/api/proyectos/{id}/nodos/{nodo}/documentos")
@exclusivo
def subir_documento(id: str, nodo: str, tipo: str = Form("resolucion"), nota: str | None = Form(None),
                    archivo: UploadFile = File(...)):
    """Un PDF que llegó del organismo (resolución, observación) o un antecedente del trámite.

    Solo se guarda y se muestra en el nodo: no cambia el estado del trámite ni la ficha.
    """
    p = _proyecto(id)
    if nodo not in {n.id for n in plantilla().nodos}:
        raise HTTPException(404, f"No existe el trámite {nodo}")
    if tipo not in documentos.TIPOS - {"fuente"}:
        raise HTTPException(400, "tipo debe ser resolucion, observacion o antecedente")
    nombre = archivo.filename or "documento.pdf"
    if not (nombre.lower().endswith(".pdf") or archivo.content_type == "application/pdf"):
        raise HTTPException(400, "Solo se aceptan archivos PDF.")
    contenido, _ = _leer_subida(archivo, nombre)
    p.documentos.append(documentos.nuevo(nombre, documentos.guardar(cartera.CARPETA / p.id, contenido), tipo, nodo,
                                         nota=(nota or "").strip() or None))
    return detalle(cartera.guardar(p))


class Edicion(BaseModel):
    clave: str
    valor: str


@app.patch("/api/proyectos/{id}/ficha")
@exclusivo
def editar(id: str, e: Edicion):
    p = _proyecto(id)
    if e.clave not in CAMPOS:
        raise HTTPException(400, f"Campo desconocido: {e.clave}")
    _editable(p, e.clave)
    try:
        convertir(e.clave, e.valor)
    except ValueError:
        raise HTTPException(400, f"«{e.valor}» no es válido para {CAMPOS[e.clave].etiqueta}")
    ficha = p.f
    antes = (motor.aplicables(ficha), motor.indecisos(ficha))
    confirmada = ficha.confirmada
    ficha.registrar(e.clave, e.valor, FUENTE_ARQUITECTO)
    if p.hilo:
        ficha.confirmada = confirmada  # completar un dato vacío no deshace la confirmación
    if p.hilo and (motor.aplicables(ficha), motor.indecisos(ficha)) != antes:
        raise HTTPException(409, f"{CAMPOS[e.clave].etiqueta} cambia qué trámites aplican, y el grafo ya es oficial: "
                                 "para eso hay que reiniciar el proyecto.")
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
class PuntoNuevo(BaseModel):
    texto: str
    afecta: list[str] = []
    que_hacer: str | None = None
    ejemplo: bool = False  # viene de los ejemplos típicos del trámite


class Evento(BaseModel):
    tipo: str  # "envio" (el encargado aprueba la propuesta) o "resolucion" (responde el organismo)
    resultado: str | None = None  # "aprobado" u "observado"
    nota: str | None = None
    puntos: list[PuntoNuevo] = []  # qué pide cambiar el organismo, si observa
    documento: str | None = None  # id del PDF de la observación ya subido al nodo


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
    nueva = None
    if ev.tipo == "resolucion" and ev.resultado == "observado":
        textos = [x for x in ev.puntos if x.texto.strip()] or (
            [PuntoNuevo(texto=ev.nota)] if (ev.nota or "").strip() else [])
        if not textos:
            raise HTTPException(400, "Indica qué observó el organismo: al menos un punto o el PDF de la observación.")
        nueva = observaciones.nueva(
            nodo, [observaciones.punto(x.texto, x.afecta, x.que_hacer, numero=str(i)) for i, x in enumerate(textos, 1)],
            "ejemplo" if all(x.ejemplo for x in textos) else "manual", documento=ev.documento or _pdf_sin_usar(p, nodo))
        ev.nota = ev.nota or "; ".join(x.texto for x in textos)
    if ev.tipo == "envio":  # tras una observación, el orquestador vuelve el nodo a «en_curso»
        faltan = observaciones.pendientes(p.observaciones, nodo)
        if faltan:
            raise HTTPException(409, f"Faltan {faltan} punto(s) de la observación por resolver antes de volver a enviar.")
        vacios = carpeta.faltantes(nodo, p.f)
        if vacios:
            raise HTTPException(409, f"Falta en la solicitud: {', '.join(vacios)}. Complétalo en la ficha antes de enviar.")
    try:
        o.responder(nodo, ev.tipo, **({"resultado": ev.resultado, "nota": ev.nota} if ev.tipo == "resolucion" else {}))
    except ValueError as error:
        raise HTTPException(409, str(error))
    if nueva:
        p.observaciones.append(nueva)
    return detalle(cartera.guardar(p))


def _pdf_sin_usar(p: cartera.Proyecto, nodo: str) -> str | None:
    """El último PDF de observación subido al nodo que todavía no está ligado a una observación."""
    usados = {o["documento"] for o in p.observaciones}
    return next((d["id"] for d in reversed(p.documentos)
                 if d["nodo"] == nodo and d["tipo"] == "observacion" and d["id"] not in usados), None)


class RespuestaPunto(BaseModel):
    respuesta: str | None = None
    resuelto: bool = False


@app.post("/api/proyectos/{id}/observaciones/{obs}/puntos/{punto}")
@exclusivo
def responder_punto(id: str, obs: str, punto: str, r: RespuestaPunto):
    """La respuesta del titular a un punto de la observación. No toca la ficha ni el trámite."""
    p = _proyecto(id)
    try:
        observaciones.responder(p.observaciones, obs, punto, r.respuesta, r.resuelto)
    except KeyError as error:
        raise HTTPException(404, str(error.args[0]))
    except ValueError as error:
        raise HTTPException(400, str(error))
    return detalle(cartera.guardar(p))


@app.get("/api/orquestador/mermaid")
def mermaid():
    """Estructura del orquestador LangGraph (despachar → agentes → esperar)."""
    return {"mermaid": motor._app().get_graph().draw_mermaid()}
