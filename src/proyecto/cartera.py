"""Cartera de la inmobiliaria: proyectos guardados en data/proyectos/<id>.json.

Los cinco proyectos de ejemplo son reales (bloque 1 de docs/fuentes_reales.md): sus
datos vienen de documentos del SEA con página. Los hitos SEA son reales; el avance de
los demás trámites es simulado para la demo y lo dice en cada nota.
"""
from __future__ import annotations

import json
import re
import shutil
import unicodedata
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

from . import documentos as docs, motor, observaciones as obs
from .ficha import Ficha

RAIZ = Path(__file__).resolve().parents[2]
CARPETA = RAIZ / "data" / "proyectos"


@dataclass
class Proyecto:
    id: str
    nombre: str
    ficha: dict = field(default_factory=lambda: Ficha().a_dict())
    mensajes: list = field(default_factory=list)
    hilo: str | None = None  # thread de LangGraph, existe desde la confirmación
    aplicables: list = field(default_factory=list)
    predio: dict | None = None  # última consulta del predio en el SII (Croma), como evidencia
    ubicacion: dict | None = None  # punto geográfico confirmado para el visor
    documentos: list = field(default_factory=list)  # PDF subidos o recibidos (ver documentos.py)
    observaciones: list = field(default_factory=list)  # puntos que pide cada organismo (ver observaciones.py)
    investigaciones: dict = field(default_factory=dict)  # último informe real por trámite
    terreno: dict | None = None  # última revisión de las capas públicas (territorio.py), como evidencia
    pospuestos: list = field(default_factory=list)  # datos que el usuario aún no tiene: no se vuelven a preguntar
    demo: int | None = None  # pasos de la demo del pitch ya mostrados (demo.py); None si no es la demo
    actualizado: str = ""

    @property
    def f(self) -> Ficha:
        return Ficha.desde_dict(self.ficha)

    def orquestador(self) -> motor.Orquestador | None:
        return motor.Orquestador(self.hilo) if self.hilo else None


def _slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40] or uuid.uuid4().hex[:8]


def guardar(p: Proyecto) -> Proyecto:
    CARPETA.mkdir(parents=True, exist_ok=True)
    p.actualizado = datetime.now().isoformat(timespec="seconds")
    ruta = CARPETA / f"{p.id}.json"
    temporal = CARPETA / f".{p.id}-{uuid.uuid4().hex}.tmp"
    try:
        temporal.write_text(json.dumps(asdict(p), ensure_ascii=False, indent=1), encoding="utf-8")
        temporal.replace(ruta)
    finally:
        temporal.unlink(missing_ok=True)
    return p


_ID = re.compile(r"[a-z0-9-]+")


def obtener(id: str) -> Proyecto:
    """KeyError si no existe o el id no es de un proyecto; ValueError si el archivo está dañado."""
    if not _ID.fullmatch(id):
        raise KeyError(id)
    ruta = CARPETA / f"{id}.json"
    if not ruta.exists():
        raise KeyError(id)
    try:
        p = Proyecto(**json.loads(ruta.read_text(encoding="utf-8")))
    except (TypeError, ValueError) as error:
        raise ValueError(f"El archivo del proyecto {id} está dañado o es de otra versión de la app.") from error
    semilla = next((s for s in _SEMILLAS if s["id"] == p.id), None)
    if semilla and not p.documentos:  # casos de ejemplo sembrados antes de que existieran los documentos
        p.documentos = _documentos_semilla(semilla)
    if semilla and not p.observaciones:  # idem para las observaciones
        p.observaciones = _OBSERVACIONES_SEMILLA.get(p.id, lambda: [])()
    return p


def listar() -> list[Proyecto]:
    sembrar()
    proyectos = []
    for r in CARPETA.glob("*.json"):
        try:
            proyectos.append(obtener(r.stem))
        except (KeyError, ValueError):
            continue  # un archivo dañado no debe tumbar toda la cartera
    return sorted(proyectos, key=lambda p: p.actualizado, reverse=True)


def vaciar() -> None:
    """Borra todos los proyectos y sus hilos del orquestador (sin dejar historial huérfano)."""
    for r in CARPETA.glob("*.json"):
        try:
            hilo = json.loads(r.read_text(encoding="utf-8")).get("hilo")
        except (OSError, ValueError, AttributeError):
            hilo = None
        if hilo:
            motor.borrar_hilo(hilo)
        r.unlink()
    for d in CARPETA.iterdir():
        if d.is_dir():
            shutil.rmtree(d, ignore_errors=True)  # los PDF subidos de cada proyecto


def borrar(id: str) -> None:
    """Quita un proyecto, su hilo del orquestador y sus PDF. Si no existe, no hace nada."""
    ruta = CARPETA / f"{id}.json"
    if _ID.fullmatch(id) and ruta.exists():
        try:
            hilo = json.loads(ruta.read_text(encoding="utf-8")).get("hilo")
        except (OSError, ValueError, AttributeError):
            hilo = None
        if hilo:
            motor.borrar_hilo(hilo)
        ruta.unlink()
    shutil.rmtree(CARPETA / id, ignore_errors=True)


def crear(nombre: str) -> Proyecto:
    base = _slug(nombre)
    id = base if not (CARPETA / f"{base}.json").exists() else f"{base}-{uuid.uuid4().hex[:4]}"
    return guardar(Proyecto(id, nombre, mensajes=[{"rol": "assistant", "texto":
        "Hola. Cuéntame el proyecto con tus palabras o sube la memoria en PDF. "
        "Armo la ficha con la fuente de cada dato y tú la confirmas."}]))


def confirmar(p: Proyecto, exigir_decisiones: bool = True) -> Proyecto:
    """exigir_decisiones=False solo para los casos reales sembrados (historia ya ocurrida)."""
    ficha = p.f
    if exigir_decisiones and motor.indecisos(ficha):
        raise ValueError("Falta decidir si aplica: " + ", ".join(motor.indecisos(ficha)))
    ficha.confirmar()
    p.ficha = ficha.a_dict()
    p.aplicables = motor.aplicables(ficha)
    p.hilo = f"{p.id}:{uuid.uuid4().hex[:6]}"
    try:
        from .especialistas import contexto
        p.orquestador().iniciar(ficha, p.aplicables, contexto(p) if exigir_decisiones else None)
        return guardar(p)
    except Exception:
        motor.borrar_hilo(p.hilo)  # que no quede un hilo a medias sin proyecto que lo use
        p.hilo = None
        ficha.confirmada = False
        p.ficha = ficha.a_dict()
        raise


def resumen(p: Proyecto) -> dict:
    """Fila de la cartera: etapa, avance y qué requiere atención."""
    ficha = p.f
    v = motor.vista(ficha, p.orquestador())
    tramites = [n for n in v["nodos"] if n["tipo"] == "tramite" and n["estado"] != "descartado"]
    cuenta = lambda e: sum(n["estado"] == e for n in tramites)
    if not ficha.confirmada:
        etapa = "Ficha en revisión"
    elif next((n for n in v["nodos"] if n["id"] == "recepcion"), {}).get("estado") == "aprobado":
        etapa = "Recepción final"
    elif next((n for n in v["nodos"] if n["id"] == "permiso"), {}).get("estado") == "aprobado":
        etapa = "En obra"
    else:
        etapa = "Trámites previos al permiso"
    atencion = [n for n in tramites if n["estado"] in ("en_curso", "observado", "falta_dato")]
    return {
        "id": p.id, "nombre": p.nombre, "comuna": ficha.valor("comuna"), "direccion": ficha.valor("direccion"),
        "viviendas": ficha.valor("viviendas"), "pisos": ficha.valor("pisos"),
        "confirmada": ficha.confirmada, "etapa": etapa, "conflictos": len(ficha.conflictos()),
        "avance": {"aprobados": cuenta("aprobado"), "total": len(tramites)},
        "conteo": {e: cuenta(e) for e in ("pendiente", "en_curso", "esperando", "observado", "aprobado", "falta_dato")},
        "atencion": [{"id": n["id"], "nombre": n["nombre"], "estado": n["estado"]} for n in atencion],
        "actualizado": p.actualizado,
    }


# ---------------------------------------------------------------- proyectos reales de ejemplo
_SEMILLAS = [
    {"id": "mirador-azul-1284", "nombre": "Edificio Mirador Azul 1284",
     "doc": "SEA · ICE Mirador Azul 2025", "datos": [
        ("direccion", "Mirador Azul 1284", "p. 14"), ("comuna", "La Florida", "p. 14"), ("uso", "residencial", "p. 1"),
        ("pisos", 26, "p. 1 (2 edificios de 21 pisos y 1 de 26)"), ("viviendas", 596, "p. 1"),
        ("estacionamientos", 458, "p. 1"), ("superficie_construida_m2", 51198, "p. 1")],
     "terreno": {"zona_tipica": False, "intersecta_cauce": False}, "abre_vias": False, "confirmar": True,
     "archivos": [("mirador_azul_ice_2025_extracto.pdf", "SEA · ICE Mirador Azul 2025", "sea", "fuente", [1, 2, 3, 4, 14]),
                  ("mirador_azul_rca_2025_extracto.pdf", "SEA · RCA Mirador Azul 2025", "sea", "resolucion", [1, 2])],
     "hitos": [("cip", "aprobado", "simulado para la demo"), ("factibilidad", "aprobado", "simulado para la demo"),
               ("aporte", "aprobado", "simulado para la demo"),
               ("sea", "aprobado", "RCA 202513001136 del 02-04-2025 (real, SEA)"),
               ("imiv", "esperando", "simulado para la demo")]},
    {"id": "tangata-manu", "nombre": "Condominio Tangata Manu (DS49)",
     "doc": "SEA · RCA Tangata Manu 2025", "datos": [
        ("direccion", "Claudio Arrau 6810", "p. 1"), ("comuna", "Pudahuel", "p. 1"), ("uso", "residencial", "p. 1"),
        ("pisos", 12, "p. 24"), ("viviendas", 352, "p. 24"), ("estacionamientos", 197, "p. 24"),
        ("superficie_construida_m2", 26113.10, "p. 3"), ("superficie_terreno_m2", 10067.00, "p. 3 (neto)"),
        ("rol_sii", "1-1", "p. 3")],
     "terreno": {"zona_tipica": False, "intersecta_cauce": False}, "abre_vias": False, "confirmar": True,
     "archivos": [("tangata_manu_rca_2025_extracto.pdf", "SEA · RCA Tangata Manu 2025", "sea", "resolucion", [1, 2, 3, 24])],
     "hitos": [("cip", "aprobado", "simulado para la demo"),
               ("sea", "aprobado", "RCA 202513001232 del 17-06-2025 (real, SEA)"),
               ("factibilidad", "esperando", "simulado para la demo")]},
    {"id": "monjitas-690", "nombre": "Edificio Monjitas 690 (modificación)",
     "doc": "SEA · ICE Monjitas 690 2025", "datos": [
        ("direccion", "Monjitas 690", "p. 1"), ("comuna", "Santiago", "p. 1"), ("uso", "mixto", "p. 3"),
        ("pisos", 16, "p. 3"), ("viviendas", 581, "p. 3 (modificación; 403 en el proyecto base)"),
        ("estacionamientos", 116, "p. 3"), ("superficie_construida_m2", 24405.81, "p. 3"),
        ("superficie_terreno_m2", 1854.96, "p. 3")],
     "terreno": {"intersecta_cauce": False}, "abre_vias": False, "confirmar": True,
     "archivos": [("monjitas_690_ice_2025_extracto.pdf", "SEA · ICE Monjitas 690 2025", "sea", "fuente", [1, 2, 3, 4, 5, 62, 63]),
                  ("monjitas_690_rca_2025_extracto.pdf", "SEA · RCA Monjitas 690 2025", "sea", "antecedente", [1, 2, 73]),
                  ("monjitas_cmn_2022_extracto.pdf", "CMN · Acta 2022 (proyecto base)", "cmn", "antecedente", [39]),
                  ("monjitas_cmn_2025_extracto.pdf", "CMN · Acta 2025 (adenda)", "cmn", "antecedente", [66])],
     "hitos": [("cip", "aprobado", "simulado para la demo"),
               ("sea", "esperando", "ICE 20251310985 del 09-05-2025; RCA de la modificación por verificar (real, SEA)"),
               ("imiv", "observado", "simulado para la demo: el revisor pide recalcular el flujo con la tasa real")]},
    {"id": "vicuna-mackenna-1432", "nombre": "Edificio Vicuña Mackenna 1432",
     "doc": "SEA · Pertinencia Vicuña Mackenna", "datos": [
        ("direccion", "Avenida Vicuña Mackenna 1432", "p. 1"), ("comuna", "Ñuñoa", "p. 1"),
        ("uso", "residencial", "p. 1"), ("pisos", 31, "p. 2"), ("viviendas", 698, "p. 2 (modificada; 778 original)"),
        ("estacionamientos", 538, "p. 2"), ("superficie_construida_m2", 44865.80, "p. 2"),
        ("superficie_terreno_m2", 8757.82, "p. 2")],
     "terreno": {"zona_tipica": False, "intersecta_cauce": False}, "abre_vias": False, "confirmar": True,
     "archivos": [("vicuna_mackenna_pertinencia_extracto.pdf", "SEA · Pertinencia Vicuña Mackenna", "sea", "resolucion", [2, 3, 7]),
                  ("vicuna_mackenna_cmn_2018_extracto.pdf", "CMN · Acta 2018 (evaluación SEA)", "cmn", "antecedente", [54])],
     "hitos": [("cip", "aprobado", "simulado para la demo"), ("factibilidad", "aprobado", "simulado para la demo"),
               ("imiv", "aprobado", "simulado para la demo"), ("aporte", "aprobado", "simulado para la demo"),
               ("sea", "aprobado", "RCA 460/2019 del 16-08-2019 (real, SEA)"),
               ("permiso", "aprobado", "simulado para la demo")]},
    {"id": "santa-gema", "nombre": "Condominios Santa Gema",
     "doc": "SEA · ICSARA Santa Gema 2026", "datos": [
        ("direccion", "Simón Bolívar 3010", "p. 69"), ("comuna", "Ñuñoa", "p. 69"), ("uso", "residencial", "p. 69"),
        ("pisos", 13, "p. 69"), ("viviendas", 693, "p. 69 (DIA)"), ("estacionamientos", 738, "p. 69"),
        ("superficie_construida_m2", 61798.84, "p. 2 (DIA)"), ("superficie_terreno_m2", 20137, "p. 69 (bruto)")],
     "conflictos": [("viviendas", 695, "SEA · ICSARA Santa Gema 2026", "p. 66 (antecedente municipal)"),
                    ("superficie_construida_m2", 58572.07, "SEA · ICSARA Santa Gema 2026", "p. 2 (anteproyecto)"),
                    ("superficie_construida_m2", 60130.66, "SEA · ICSARA Santa Gema 2026", "p. 2 (IMIV)")],
     "terreno": {}, "abre_vias": None, "confirmar": False, "hitos": [],
     "archivos": [("santa_gema_icsara_2026_extracto.pdf", "SEA · ICSARA Santa Gema 2026", "sea", "observacion", [2, 66, 69]),
                  ("santa_gema_pac_2026_extracto.pdf", "SEA · Resolución PAC Santa Gema 2026", "sea", "antecedente", [1, 8])]},
]


def _icsara_santa_gema() -> list[dict]:
    """Puntos reales del ICSARA del SEA (carta 20261310345, 28-01-2026), página 2 del original."""
    pts = [
        ("1.1", "Se solicita al Titular actualizar la fecha de inicio y término para cada fase del Proyecto "
                "(Construcción, Operación), acorde al formato presentado.", [],
         "Completar la tabla de fechas de construcción y operación."),
        ("1.2", "Se solicita aclarar si el Proyecto incluye la construcción de locales comerciales, supermercados, "
                "restaurantes, por ejemplo, o alguna otra instalación, que requieran descargar aguas al sistema de "
                "alcantarillado cumpliendo con el D.S N°609/1998 del Ministerio de Obras Públicas.", ["uso"],
         "Declarar si hay locales u otras descargas y, si las hay, cómo cumplen el DS 609."),
        ("1.3", "El Titular debe aclarar las superficies declaradas en el Proyecto referidas al Art. 5.1.10 y 5.1.11 "
                "OGUC: el Anteproyecto aprobado contempla 58.572,07 m², la DIA declara 61.798,84 m² y el IMIV "
                "aprobado se basa en 60.130,66 m².", ["superficie_construida_m2"],
         "Elegir la superficie correcta y explicar por qué difiere del anteproyecto y del IMIV."),
        ("1.4 a", "Se observan diferencias en la superficie de terreno y la superficie total edificada, respecto de lo "
                  "aprobado en Anteproyecto 09/2025. Revisar, aclarar o corregir.",
         ["superficie_terreno_m2", "superficie_construida_m2"], "Alinear las superficies con el anteproyecto o justificar."),
        ("1.4 b", "Se observan diferencias en la altura de los edificios, respecto de lo aprobado en Anteproyecto 09/2025.",
         ["pisos"], "Confirmar los pisos de cada edificio frente al anteproyecto."),
        ("1.4 c", "Se observan diferencias en la cantidad de departamentos del conjunto, respecto de lo aprobado en "
                  "Anteproyecto 09/2025. Revisar, aclarar o corregir.", ["viviendas"],
         "Elegir entre 693 (DIA) y 695 (anteproyecto) y explicar la diferencia."),
        ("1.4 d", "Se observa discrepancia en la cantidad de accesos vehiculares y peatonales al conjunto, respecto de lo "
                  "aprobado en Anteproyecto 09/2025. Revisar, aclarar o corregir.", [],
         "Corregir la figura de accesos o justificar el cambio."),
    ]
    puntos = [obs.punto(t, a, q, numero=n, pagina=2, id=f"sg{i}") for i, (n, t, a, q) in enumerate(pts, 1)]
    return [obs.nueva("sea", puntos, "real", documento="santa_gema_icsara_2026",
                      referencia="ICSARA, carta 20261310345", fecha="2026-01-28", id="icsara-santa-gema")]


def _imiv_monjitas() -> list[dict]:
    t, a, q = obs.EJEMPLOS["imiv"][0]
    return [obs.nueva("imiv", [obs.punto(t, a, q, numero="1", id="mj1")], "ejemplo", id="imiv-monjitas")]


_OBSERVACIONES_SEMILLA = {"santa-gema": _icsara_santa_gema, "monjitas-690": _imiv_monjitas}


def _documentos_semilla(s: dict) -> list[dict]:
    return [docs.nuevo(archivo, archivo, tipo, nodo, fuente, paginas,
                       id=archivo.removesuffix("_extracto.pdf"), extracto=True)
            for archivo, fuente, nodo, tipo, paginas in s.get("archivos", [])]


def _avanzar(p: Proyecto, nodo: str, meta: str, nota: str) -> None:
    o = p.orquestador()
    estado = lambda: o.estado().get("estados", {}).get(nodo)
    if estado() == "en_curso":
        o.responder(nodo, "envio")
    if meta == "esperando" or estado() != "esperando":
        return
    o.responder(nodo, "resolucion", resultado="aprobado" if meta == "aprobado" else "observado", nota=nota)


def sembrar(forzar: bool = False) -> None:
    """Crea los proyectos reales de ejemplo si la cartera está vacía."""
    CARPETA.mkdir(parents=True, exist_ok=True)
    if any(CARPETA.glob("*.json")) and not forzar:
        return
    for s in reversed(_SEMILLAS):
        ficha = Ficha()
        for clave, valor, pagina in s["datos"]:
            ficha.registrar(clave, valor, f"{s['doc']}, {pagina}")
        for clave, valor, doc, pagina in s.get("conflictos", []):
            ficha.registrar(clave, valor, f"{doc}, {pagina}")
        for clave, valor in s["terreno"].items():
            ficha.registrar(clave, valor, "capa pública (simulado para la demo)")
        if s["abre_vias"] is not None:
            ficha.registrar("abre_vias", s["abre_vias"], "declarado por el encargado (demo)")
        p = Proyecto(s["id"], s["nombre"], ficha.a_dict(), mensajes=[{"rol": "assistant", "texto":
            f"Armé la ficha desde **{s['doc']}** (documento público del SEA). Cada dato tiene su página."
            + (" Hay valores que no calzan entre antecedentes: elige el correcto antes de confirmar."
               if s.get("conflictos") else "")}])
        p.documentos = _documentos_semilla(s)
        p.observaciones = _OBSERVACIONES_SEMILLA.get(s["id"], lambda: [])()
        guardar(p)
        if s["confirmar"]:
            p = confirmar(p, exigir_decisiones=False)
            for nodo, meta, nota in s["hitos"]:
                _avanzar(p, nodo, meta, nota)
            guardar(p)
