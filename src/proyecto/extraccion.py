"""Agente titular: convierte conversación y PDF en datos de la ficha, cada uno con su cita.

Usa un LLM compatible con la API de OpenAI (variables VELUM_*). Si no está
configurado, o falla, usa reglas simples para no dejar la demo sin extracción.
El LLM solo extrae: toda cita se verifica contra el texto fuente y se descarta
si no aparece literalmente.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
from dataclasses import dataclass
from typing import BinaryIO

from .ficha import CAMPOS


@dataclass
class Extraido:
    campo: str
    valor: object
    fuente: str
    cita: str


@dataclass
class Fragmento:
    texto: str
    fuente: str  # "conversación" o "memoria.pdf, p. 3"


# ---------------------------------------------------------------- PDF

def leer_pdf(archivo: BinaryIO, nombre: str) -> list[Fragmento]:
    """Un fragmento por página con texto. Los PDF escaneados (sin texto) no se leen."""
    from pypdf import PdfReader

    fragmentos = []
    for numero, pagina in enumerate(PdfReader(archivo).pages, start=1):
        texto = (pagina.extract_text() or "").strip()
        if texto:
            fragmentos.append(Fragmento(texto, f"{nombre}, p. {numero}"))
    return fragmentos


# ---------------------------------------------------------------- utilidades

def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKC", texto).lower()
    return re.sub(r"\s+", " ", texto).strip()


def cita_valida(cita: str, texto: str) -> bool:
    return bool(cita.strip()) and _normalizar(cita) in _normalizar(texto)


def _oracion(texto: str, inicio: int, fin: int) -> str:
    """La oración que contiene el tramo [inicio, fin), para usarla de cita."""
    # ". " y no "." para no cortar números como 1.250
    separadores = (". ", "\n", ";")
    izq = max(texto.rfind(s, 0, inicio) for s in separadores)
    der = min([p for p in (texto.find(s, fin) for s in separadores) if p != -1] or [len(texto)])
    return texto[izq + 1:der].strip()


# ---------------------------------------------------------------- reglas simples

_NUM = r"(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)"
_COMUNAS = ["Providencia", "Maipú", "Santiago", "Ñuñoa", "Las Condes", "La Florida",
            "Puente Alto", "San Miguel", "Estación Central", "Independencia", "Recoleta",
            "Macul", "La Cisterna", "San Joaquín", "Vitacura", "Lo Barnechea", "Quinta Normal",
            "Peñalolén", "La Reina", "Quilicura", "Huechuraba", "Conchalí", "Cerrillos",
            "Pudahuel", "San Bernardo"]

_PATRONES: list[tuple[str, str, object]] = [
    ("pisos", rf"{_NUM}\s*pisos", None),
    ("viviendas", rf"{_NUM}\s*(?:viviendas|departamentos|deptos?\b|unidades de vivienda)", None),
    ("estacionamientos", rf"{_NUM}\s*(?:estacionamientos|estac\.)", None),
    ("superficie_construida_m2",
     rf"superficie\s+(?:total\s+)?(?:edificada|construida)[^\d\n]{{0,30}}{_NUM}\s*m", None),
    ("superficie_terreno_m2",
     rf"(?:superficie\s+(?:del\s+)?(?:terreno|predio)|terreno\s+de)[^\d\n]{{0,30}}{_NUM}\s*m", None),
    ("flujo_hora_punta_veh", rf"{_NUM}\s*veh(?:[íi]culos)?\s*/\s*h", None),
    ("rol_sii", r"\brol(?:\s+sii)?\s*(?:n[°º.]?\s*)?[:\s]\s*(\d{1,5}-\d{1,5})", None),
    ("direccion", r"direcci[oó]n\s*:?\s+([^\n,;]+?\d{1,5})\b", None),
    ("direccion", r"\b((?:av(?:enida)?\.?|calle|pasaje)\s+[^\n,;]{2,40}?\s\d{1,5})\b", None),
    ("comuna", r"comuna\s+(?:de\s+)?(" + "|".join(_COMUNAS) + r")\b", None),
    ("comuna", r"\b(" + "|".join(_COMUNAS) + r")\b", None),
    ("uso", r"\b(residencial|habitacional|vivienda)\b", "residencial"),
    ("uso", r"\b(oficinas)\b", "oficinas"),
    ("abre_vias", r"\bno\s+(?:abre|modifica)\s+(?:ni\s+modifica\s+)?v[íi]as\b|\bsin\s+apertura\s+de\s+v[íi]as\b", False),
    ("abre_vias", r"\b(?:abre|apertura de|modifica)\s+(?:una\s+)?v[íi]as?\b", True),
    ("zona_tipica", r"\bno\s+(?:est[áa]\s+)?(?:en|dentro de)\s+(?:una\s+)?zona\s+t[íi]pica\b", False),
    ("zona_tipica", r"\b(?:en|dentro de)\s+(?:una\s+)?zona\s+t[íi]pica\b", True),
]


def extraer_con_reglas(fragmento: Fragmento) -> list[Extraido]:
    vistos: set[str] = set()
    salida = []
    for campo, patron, fijo in _PATRONES:
        if campo in vistos:
            continue
        m = re.search(patron, fragmento.texto, re.IGNORECASE)
        if not m:
            continue
        valor = fijo if fijo is not None else m.group(1)
        if campo == "comuna":
            valor = next(c for c in _COMUNAS if c.lower() == m.group(1).lower())
        salida.append(Extraido(campo, valor, fragmento.fuente,
                               _oracion(fragmento.texto, m.start(), m.end())))
        vistos.add(campo)
    return salida


# ---------------------------------------------------------------- LLM

def llm_configurado() -> bool:
    return bool(os.getenv("VELUM_BASE_URL") and os.getenv("VELUM_MODEL"))


_INSTRUCCIONES = """Eres el agente titular de un sistema de permisos de edificación en Chile.
Extrae del texto los datos del proyecto que correspondan a estos campos:

{campos}

Reglas:
- Solo datos que el texto dice explícitamente. No supongas ni calcules.
- "cita" debe ser una copia literal y breve del texto que respalda el valor.
- "fuente" es la etiqueta entre corchetes del fragmento donde está la cita.
- Números sin unidades ni separador de miles. Sí/no como true/false.
Responde solo JSON: {{"datos": [{{"campo": "...", "valor": ..., "fuente": "...", "cita": "..."}}]}}"""


def _descripcion_campos() -> str:
    return "\n".join(f"- {c.clave}: {c.etiqueta}"
                     f"{' (' + c.unidad + ')' if c.unidad else ''} [{c.tipo.__name__}]"
                     for c in CAMPOS.values())


def extraer_con_llm(fragmentos: list[Fragmento], max_chars: int = 60_000) -> list[Extraido]:
    from openai import OpenAI

    cliente = OpenAI(base_url=os.environ["VELUM_BASE_URL"],
                     api_key=os.getenv("VELUM_API_KEY") or "sin-clave")
    texto = "\n\n".join(f"[{f.fuente}]\n{f.texto}" for f in fragmentos)[:max_chars]
    respuesta = cliente.chat.completions.create(
        model=os.environ["VELUM_MODEL"],
        temperature=0,
        messages=[{"role": "system", "content": _INSTRUCCIONES.format(campos=_descripcion_campos())},
                  {"role": "user", "content": texto}],
    )
    contenido = respuesta.choices[0].message.content or ""
    m = re.search(r"\{.*\}", contenido, re.DOTALL)
    datos = json.loads(m.group(0)).get("datos", []) if m else []

    por_fuente = {f.fuente: f.texto for f in fragmentos}
    salida = []
    for d in datos:
        campo, cita = d.get("campo"), str(d.get("cita", ""))
        fuente = d.get("fuente") if d.get("fuente") in por_fuente else None
        if campo not in CAMPOS:
            continue
        # La evidencia manda: sin cita literal verificable, el dato no entra.
        candidatas = [fuente] if fuente else list(por_fuente)
        fuente = next((f for f in candidatas if cita_valida(cita, por_fuente[f])), None)
        if fuente:
            salida.append(Extraido(campo, d.get("valor"), fuente, cita))
    return salida


# ---------------------------------------------------------------- entrada única

def extraer(fragmentos: list[Fragmento]) -> tuple[list[Extraido], str]:
    """Devuelve los datos extraídos y el método usado ('llm' o 'reglas')."""
    if llm_configurado():
        try:
            return extraer_con_llm(fragmentos), "llm"
        except Exception as error:  # la demo sigue aunque el LLM falle
            metodo = f"reglas (LLM falló: {type(error).__name__})"
    else:
        metodo = "reglas"
    return [e for f in fragmentos for e in extraer_con_reglas(f)], metodo
