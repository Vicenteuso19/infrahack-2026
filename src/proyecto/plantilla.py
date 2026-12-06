"""Plantilla del grafo de trámites: nodos, aristas y catálogo de cada agente.

La plantilla vive en docs/data/plantilla_residencial.json y es la fuente de verdad
del grafo. Aquí solo se carga, se valida y se consulta.
"""
from __future__ import annotations

import re
from functools import lru_cache
from graphlib import TopologicalSorter
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, model_validator

RAIZ = Path(__file__).resolve().parents[2]
RUTA = RAIZ / "docs" / "data" / "plantilla_residencial.json"
FUENTES = RAIZ / "docs" / "fuentes_reales.md"

TipoArista = Literal["alimenta", "precede", "por_verificar", "orden_practico", "se_activa_si", "requiere_revision"]
# Aristas que obligan a esperar al nodo de origen antes de partir.
BLOQUEAN = {"alimenta", "precede", "por_verificar", "orden_practico"}


class Nodo(BaseModel):
    id: str
    nombre: str
    organismo: str
    tipo: Literal["entrada", "tramite"]
    regla: str  # "siempre", "opcional" o el id de una regla en organismos.py
    agente: str | None = None
    canal: str | None = None
    plazo: str | None = None
    plazo_dias: int | None = None
    catalogo: str | None = None  # título de la sección en docs/fuentes_reales.md
    columna: int = 0
    carril: int = 0


class Arista(BaseModel):
    origen: str
    destino: str
    tipo: TipoArista
    documento: str = ""


class Plantilla(BaseModel):
    id: str
    nombre: str
    origen: str = ""
    nodos: list[Nodo]
    aristas: list[Arista]

    @model_validator(mode="after")
    def _coherente(self):
        ids = {n.id for n in self.nodos}
        if len(ids) != len(self.nodos):
            raise ValueError("ids de nodo repetidos")
        for a in self.aristas:
            if a.origen not in ids or a.destino not in ids:
                raise ValueError(f"arista con nodo inexistente: {a.origen} → {a.destino}")
        tuple(TopologicalSorter(self.predecesores()).static_order())  # falla si hay ciclos
        return self

    def nodo(self, id: str) -> Nodo:
        return next(n for n in self.nodos if n.id == id)

    def predecesores(self, solo_bloqueantes: bool = False) -> dict[str, set[str]]:
        pred: dict[str, set[str]] = {n.id: set() for n in self.nodos}
        for a in self.aristas:
            if not solo_bloqueantes or a.tipo in BLOQUEAN:
                pred[a.destino].add(a.origen)
        return pred

    def tramites(self) -> list[Nodo]:
        return [n for n in self.nodos if n.tipo == "tramite"]


@lru_cache
def cargar(ruta: Path = RUTA) -> Plantilla:
    return Plantilla.model_validate_json(ruta.read_text(encoding="utf-8"))


@lru_cache
def catalogo(titulo: str | None) -> tuple[str, ...]:
    """Líneas del catálogo de un trámite (bloque 3 de docs/fuentes_reales.md)."""
    if not titulo:
        return ()
    texto = FUENTES.read_text(encoding="utf-8")
    if f"#### {titulo}" not in texto:
        return ()
    seccion = texto.split(f"#### {titulo}")[1].split("\n#### ")[0].split("\n### ")[0].split("\n## ")[0]
    return tuple(re.sub(r"^(- |\d+\. )", "", l.strip()) for l in seccion.splitlines()
                 if re.match(r"^(- |\d+\. )", l.strip()))
