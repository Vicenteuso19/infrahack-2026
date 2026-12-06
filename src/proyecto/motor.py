"""Motor del grafo: qué nodos aplican y en qué estado está cada uno.

- Antes de confirmar la ficha, el grafo es la plantilla evaluada contra la ficha:
  cada trámite queda como "falta_dato", "descartado" o "pendiente" (opción B).
- Al confirmar, el proyecto corre en LangGraph: "despachar" activa a los agentes cuyos
  trámites tienen sus dependencias aprobadas; cada agente (un nodo por organismo)
  prepara su propuesta; "esperar" se pausa hasta el siguiente evento: el encargado
  aprueba un envío o un organismo responde. El estado se guarda en SQLite y se retoma
  en otro proceso.

Las reglas deciden; los agentes proponen; ninguna propuesta se envía sin un humano.
"""
from __future__ import annotations

import operator
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, Send, interrupt

from .ficha import CAMPOS, Ficha
from . import carpeta
from .organismos import consulta, etiqueta_decision, faltan_para_decidir
from .plantilla import BLOQUEAN, Nodo, Plantilla, cargar, catalogo

RAIZ = Path(__file__).resolve().parents[2]
BD = RAIZ / "data" / "orquestador.sqlite"


# ---------------------------------------------------------------- reglas por nodo
def evaluar(nodo: Nodo, ficha: Ficha) -> tuple[bool | None, str]:
    """¿Aplica el nodo a este proyecto? (True / False / None = falta un dato) y por qué."""
    if nodo.regla == "siempre":
        return True, "Aplica a toda obra nueva residencial."
    if nodo.regla == "opcional":
        return False, "Opcional: el titular no declaró un anteproyecto."
    c = consulta(nodo.regla, ficha)
    if c is None:
        return None, f"Sin regla para {nodo.regla}."
    return c.aplica, c.regla


def indecisos(ficha: Ficha, plantilla: Plantilla | None = None) -> list[str]:
    """Trámites que aún no se sabe si aplican porque falta un dato."""
    plantilla = plantilla or cargar()
    return [n.nombre for n in plantilla.tramites() if evaluar(n, ficha)[0] is None]


def aplicables(ficha: Ficha, plantilla: Plantilla | None = None) -> list[str]:
    plantilla = plantilla or cargar()
    return [n.id for n in plantilla.tramites() if evaluar(n, ficha)[0] is True]


def propuesta(nodo: Nodo, ficha: Ficha, documentos: dict[str, str]) -> dict:
    """Lo que el agente del nodo propone enviar al organismo. No se envía solo."""
    c = consulta(nodo.regla, ficha) if nodo.regla not in ("siempre", "opcional") else None
    plantilla = cargar()
    recibidos = [{"de": a.origen, "documento": a.documento or a.origen,
                  "llego": a.origen in documentos}
                 for a in plantilla.aristas
                 if a.destino == nodo.id and a.tipo in BLOQUEAN and plantilla.nodo(a.origen).tipo == "tramite"]
    return {
        "agente": nodo.agente,
        "pregunta": c.pregunta if c else None,
        "envia": [{"dato": d, "valor": v, "fuente": f} for d, v, f in (c.envia if c else [])],
        "falta": [CAMPOS[k].etiqueta for k in (c.falta if c else [])],
        "requisitos": [{"texto": t, "fuente": f"docs/fuentes_reales.md § {nodo.catalogo}"}
                       for t in catalogo(nodo.catalogo)],
        "recibidos": recibidos,
    }


# ---------------------------------------------------------------- orquestador LangGraph
class Expediente(TypedDict):
    ficha: dict
    contexto: dict
    aplicables: list
    estados: Annotated[dict, operator.or_]       # nodo -> en_curso | esperando | observado | aprobado
    observaciones: Annotated[dict, operator.or_]  # nodo -> [texto]
    documentos: Annotated[dict, operator.or_]     # lo que fluye por las aristas
    propuestas: Annotated[dict, operator.or_]
    bitacora: Annotated[list, operator.add]


def listos(e: Expediente, plantilla: Plantilla) -> list[str]:
    """Trámites cuyo agente debe trabajar: dependencias aprobadas y sin propuesta vigente."""
    activos = set(e["aplicables"])
    pred = plantilla.predecesores(solo_bloqueantes=True)
    return [n for n in e["aplicables"]
            if e["estados"].get(n) in (None, "observado")
            and all(e["estados"].get(p) == "aprobado" for p in pred[n] & activos)]


def _despachar(plantilla: Plantilla):
    def despachar(e: Expediente):
        envios = [Send(plantilla.nodo(n).agente, {"nodo": n, "ficha": e["ficha"],
                                                   "contexto": e.get("contexto", {}),
                                                   "documentos": e["documentos"],
                                                   "observaciones": e["observaciones"].get(n, [])})
                  for n in listos(e, plantilla)]
        if envios:
            return envios
        if e["aplicables"] and all(e["estados"].get(n) == "aprobado" for n in e["aplicables"]):
            return END
        return "esperar"
    return despachar


def _agente(nombre: str, plantilla: Plantilla):
    def agente(tarea: dict) -> dict:
        nodo = plantilla.nodo(tarea["nodo"])
        p = propuesta(nodo, Ficha.desde_dict(tarea["ficha"]), tarea["documentos"])
        p["responde_a"] = tarea["observaciones"]
        if tarea.get("contexto", {}).get("proyecto"):
            from .especialistas import revisar
            p["investigacion"] = revisar(nodo, Ficha.desde_dict(tarea["ficha"]), tarea["contexto"],
                                        recibidos=tarea["documentos"], observaciones=tarea["observaciones"])
        accion = "corrigió" if tarea["observaciones"] else "preparó"
        return {"propuestas": {nodo.id: p}, "estados": {nodo.id: "en_curso"},
                "bitacora": [f"{nombre}: {accion} la propuesta para {nodo.organismo} ({nodo.nombre})"]}
    agente.__name__ = nombre
    return agente


def _esperar(plantilla: Plantilla):
    def esperar(e: Expediente) -> dict:
        ev = interrupt({"esperando": {n: s for n, s in e["estados"].items() if s != "aprobado"}})
        nodo = plantilla.nodo(ev["nodo"])
        actual = e["estados"].get(nodo.id)
        if ev["tipo"] == "envio" and actual == "en_curso":
            return {"estados": {nodo.id: "esperando"},
                    "bitacora": [f"Encargado aprobó el envío a {nodo.organismo} ({nodo.nombre})"]}
        if ev["tipo"] == "resolucion" and actual == "esperando":
            if ev.get("resultado") == "aprobado":
                return {"estados": {nodo.id: "aprobado"},
                        "documentos": {nodo.id: ev.get("nota") or f"{nodo.nombre} aprobado"},
                        "bitacora": [f"{nodo.organismo}: aprobó {nodo.nombre}"]}
            nota = ev.get("nota") or "Observado por el organismo"
            return {"estados": {nodo.id: "observado"},
                    "observaciones": {nodo.id: [*e["observaciones"].get(nodo.id, []), nota]},
                    "bitacora": [f"{nodo.organismo}: observó {nodo.nombre}: {nota}"]}
        return {"bitacora": [f"Evento ignorado: {ev['tipo']} en {nodo.id} ({actual})"]}
    return esperar


def construir(checkpointer=None, plantilla: Plantilla | None = None):
    """Grafo de LangGraph: despachar → agentes (en paralelo) → esperar eventos → despachar.

    Un solo punto de pausa evita que un trámite en espera bloquee a los demás.
    """
    plantilla = plantilla or cargar()
    agentes = sorted({n.agente for n in plantilla.tramites() if n.agente})
    g = StateGraph(Expediente)
    g.add_node("despachar", lambda e: {})  # el enrutamiento lo hace la arista condicional
    for a in agentes:
        g.add_node(a, _agente(a, plantilla))
        g.add_edge(a, "esperar")
    g.add_node("esperar", _esperar(plantilla))
    g.add_edge(START, "despachar")
    g.add_conditional_edges("despachar", _despachar(plantilla), [*agentes, "esperar", END])
    g.add_edge("esperar", "despachar")
    return g.compile(checkpointer=checkpointer)


@lru_cache
def _checkpointer() -> SqliteSaver:
    BD.parent.mkdir(parents=True, exist_ok=True)
    return SqliteSaver(sqlite3.connect(BD, check_same_thread=False))


@lru_cache
def _app():
    return construir(_checkpointer())


def borrar_hilo(hilo: str) -> None:
    """Quita del orquestador el historial de un proyecto que ya no existe."""
    _checkpointer().delete_thread(hilo)


class Orquestador:
    """Un proyecto confirmado corriendo en LangGraph (un hilo por confirmación)."""

    def __init__(self, hilo: str):
        self.config = {"configurable": {"thread_id": hilo}}
        self.app = _app()

    def iniciar(self, ficha: Ficha, ids_aplicables: list[str], contexto: dict | None = None) -> None:
        if not self.app.get_state(self.config).values:
            self.app.invoke({"ficha": ficha.a_dict(), "contexto": contexto or {}, "aplicables": ids_aplicables, "estados": {},
                             "observaciones": {}, "documentos": {}, "propuestas": {},
                             "bitacora": ["Ficha confirmada: el grafo queda oficial y parten los trámites"]},
                            self.config)

    def estado(self) -> dict[str, Any]:
        return self.app.get_state(self.config).values

    def existe(self) -> bool:
        """False si el hilo se perdió (por ejemplo, se borró la base del orquestador)."""
        return bool(self.estado())

    def actualizar_contexto(self, ficha: Ficha, contexto: dict) -> None:
        """Completar datos y subir antecedentes actualiza el contexto del siguiente despacho."""
        self.app.update_state(self.config, {"ficha": ficha.a_dict(), "contexto": contexto})

    def responder(self, nodo: str, tipo: str, **datos) -> None:
        actual = self.estado().get("estados", {}).get(nodo)
        esperado = {"envio": "en_curso", "resolucion": "esperando"}[tipo]
        if actual != esperado:
            raise ValueError(f"{nodo} está en «{actual}»: no corresponde «{tipo}»")
        self.app.invoke(Command(resume={"nodo": nodo, "tipo": tipo, **datos}), self.config)


# ---------------------------------------------------------------- vista para la interfaz
def vista(ficha: Ficha, orq: Orquestador | None, plantilla: Plantilla | None = None) -> dict:
    """Nodos y aristas con su estado, listos para dibujar."""
    plantilla = plantilla or cargar()
    valores = orq.estado() if orq else {}
    estados, propuestas = valores.get("estados", {}), valores.get("propuestas", {})
    observaciones = valores.get("observaciones", {})
    pred = plantilla.predecesores(solo_bloqueantes=True)
    aplica = {n.id: evaluar(n, ficha) for n in plantilla.tramites()}
    terreno_ok = all(k in ficha.datos for k in ("zona_tipica",)) or ficha.confirmada

    def estado_de(n: Nodo) -> str:
        if n.tipo == "entrada":
            if ficha.confirmada:
                return "aprobado"
            if n.id == "terreno" and not terreno_ok:
                return "falta_dato"
            return "en_curso"
        a = aplica[n.id][0]
        if a is None:
            return "falta_dato"
        if a is False:
            return "descartado"
        if not ficha.confirmada or orq is None:
            return "pendiente"
        e = estados.get(n.id, "pendiente")
        # el agente ya corrigió tras una observación: el encargado debe revisar y reenviar
        return "observado" if e == "en_curso" and observaciones.get(n.id) else e

    nodos = []
    for n in plantilla.nodos:
        e = estado_de(n)
        bloqueado = [p for p in sorted(pred[n.id])
                     if plantilla.nodo(p).tipo == "tramite" and aplica[p][0] is True
                     and estados.get(p) != "aprobado"] if e == "pendiente" else []
        prop = propuestas.get(n.id) or (
            propuesta(n, ficha, {}) if n.tipo == "tramite" and aplica[n.id][0] else None)
        nodos.append({
            **n.model_dump(), "estado": e,
            "aplica": True if n.tipo == "entrada" else aplica[n.id][0],
            "motivo": "Dato de entrada" if n.tipo == "entrada" else aplica[n.id][1],
            "decision": None if n.tipo == "entrada" else etiqueta_decision(n.regla, ficha, aplica[n.id][0]),
            "falta_para_decidir": faltan_para_decidir(n.regla, ficha) if e == "falta_dato" and n.tipo == "tramite" else [],
            "bloqueado_por": bloqueado,
            "observaciones": observaciones.get(n.id, []),
            "propuesta": prop,
            "carpeta": carpeta.armar(n, ficha, prop, e, observaciones.get(n.id, [])) if prop else None,
        })
    vivos = {x["id"] for x in nodos if x["estado"] != "descartado"}
    aristas = [{**a.model_dump(), "activa": a.origen in vivos and a.destino in vivos}
               for a in plantilla.aristas]
    return {"nodos": nodos, "aristas": aristas, "bitacora": valores.get("bitacora", [])}
