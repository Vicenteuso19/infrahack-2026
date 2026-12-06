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

_VIVIENDAS = r"(?:viviendas|departamentos|deptos?\b|unidades de vivienda)"
_SUP = r"(?:superficie|sup\.?)"
_NO_EN = (r"\bno\s+(?:se\s+)?(?:(?:est[áa]|emplaza|ubica|encuentra|localiza|inserta)\s+)?"
          r"(?:en|dentro\s+de)\s+(?:una\s+|la\s+)?")
_MAYUS = r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+"

# El orden importa: para cada campo gana el primer patrón que calza (el total antes que una etapa,
# la negación antes que la afirmación).
_PATRONES: list[tuple[str, str, object]] = [
    ("pisos", rf"{_NUM}\s*pisos", None),
    ("viviendas", rf"\btotal\s*(?:de\s*)?:?\s*{_NUM}\s*{_VIVIENDAS}", None),
    ("viviendas", rf"{_NUM}\s*{_VIVIENDAS}", None),
    ("estacionamientos", rf"{_NUM}\s*(?:estacionamientos|estac\.)", None),
    ("estacionamientos", r"\b(?:sin|no\s+(?:tiene|contempla|considera))\s+estacionamientos\b", 0),
    ("superficie_construida_m2",
     rf"{_SUP}\s+(?:total\s+)?(?:edificada|construida)[^\d\n]{{0,30}}{_NUM}\s*m", None),
    ("superficie_construida_m2", rf"\bse\s+construir[áa]n\s+{_NUM}\s*m", None),
    ("superficie_construida_m2", rf"{_NUM}\s*m(?:2|²)\s+(?:construidos|edificados)", None),
    ("superficie_terreno_m2",
     rf"(?:{_SUP}\s+(?:del\s+)?(?:terreno|predio)|terreno\s+de)[^\d\n]{{0,30}}{_NUM}\s*m", None),
    ("superficie_terreno_m2", rf"\b(?:terreno|predio)\s+(?:tiene|posee|mide|es\s+de)\s+{_NUM}\s*m", None),
    ("flujo_hora_punta_veh", rf"{_NUM}\s*veh(?:[íi]culos)?\s*/\s*h", None),
    ("rol_sii", r"\brol(?:\s+sii|\s+de\s+aval[úu]o(?:\s+fiscal)?)?\s*(?:n[°º.]?\s*)?[:\s]\s*(\d{1,5}-\d{1,5})", None),
    ("direccion", r"direcci[oó]n\s*:?\s+([^\n,;]+?\d{1,5})\b", None),
    ("direccion", r"\b((?:av(?:enida)?\.?|calle|pasaje)\s+[^\n,;]{2,40}?\s\d{1,5})\b", None),
    ("comuna", r"comuna\s+(?:de\s+)?(" + "|".join(_COMUNAS) + r")\b", None),
    # comunas fuera de la lista (regiones): solo si el texto dice «comuna de …» con mayúscula
    ("comuna", rf"comuna\s+(?:de\s+)?((?-i:{_MAYUS}(?:\s+(?:de\s+la\s+|del\s+|de\s+)?{_MAYUS}){{0,3}}))", None),
    ("comuna", r"\b(" + "|".join(_COMUNAS) + r")\b", None),
    ("uso", r"\b(?:uso|destino|edificio|proyecto)\s+mixto\b", "mixto"),
    ("uso", r"\b(residencial|habitacional|vivienda)\b", "residencial"),
    ("uso", r"\b(oficinas)\b", "oficinas"),
    ("abre_vias", r"\bno\s+(?:abre|modifica)\s+(?:ni\s+modifica\s+)?v[íi]as\b|\bsin\s+apertura\s+de\s+v[íi]as\b", False),
    ("abre_vias", r"\b(?:abre|apertura de|modifica)\s+(?:una\s+)?v[íi]as?\b", True),
    ("zona_tipica", _NO_EN + r"zona\s+t[íi]pica\b", False),
    ("zona_tipica", r"\bfuera\s+de\s+(?:una\s+|la\s+)?zona\s+t[íi]pica\b", False),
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
            valor = next((c for c in _COMUNAS if c.lower() == m.group(1).lower()), m.group(1))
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
            datos = extraer_con_llm(fragmentos)
        except Exception as error:  # la demo sigue aunque el LLM falle
            metodo = f"reglas (LLM falló: {type(error).__name__})"
        else:
            # las reglas completan solo lo que el modelo no devolvió (p. ej. «rol de avalúo»)
            vistos = {e.campo for e in datos}
            extra = []
            for e in (e for f in fragmentos for e in extraer_con_reglas(f)):
                if e.campo not in vistos:
                    extra.append(e)
                    vistos.add(e.campo)
            return datos + extra, "llm + reglas" if extra else "llm"
    else:
        metodo = "reglas"
    return [e for f in fragmentos for e in extraer_con_reglas(f)], metodo
