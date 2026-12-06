"""Agente titular: el único que conversa con el encargado del proyecto.

Reparto de responsabilidades:
1. El LLM extrae datos con cita literal (extraccion.py); el código los valida y registra.
2. El código decide qué se dedujo, qué trámites aplican y qué preguntar.
3. El LLM redacta la respuesta en tono natural, usando solo lo que el código le entrega.
   Si el LLM no está o falla, se responde con texto fijo.
Al final de cada respuesta el código agrega qué anotó, para que sea verificable.
"""
from __future__ import annotations

import json
import os

from .extraccion import Fragmento, extraer, llm_configurado
from .ficha import CAMPOS, Ficha, convertir
from .organismos import deducidos, plan


def mostrar(valor) -> str:
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return "sí" if valor else "no"
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    if isinstance(valor, int):
        return f"{valor:,}".replace(",", ".")
    if isinstance(valor, float):
        return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return str(valor)


def responder(ficha: Ficha, fragmentos: list[Fragmento], mensaje: str | None = None,
              historial: list[dict] | None = None) -> str:
    """Registra lo extraído en la ficha y devuelve la respuesta del agente titular.

    mensaje: lo que escribió el usuario (o una descripción, si subió un PDF).
    historial: mensajes anteriores [{rol, texto}], para que la conversación tenga hilo.
    """
    antes = {t["tramite"]: t["aplica"] for t in _tramites(ficha)}
    extraidos, metodo = extraer(fragmentos)
    anotados =[e for e in extraidos if ficha.registrar(e.campo, e.valor, e.fuente, e.cita)]
    deduc = deducidos(ficha)
    nuevos = {e.campo for e in anotados}
    avisar = [k for k in deduc if (k == "flujo_hora_punta_veh" and "viviendas" in nuevos)
              or (k == "zona_saturada" and "comuna" in nuevos)]
    preguntas = _preguntas(ficha, deduc)
    tramites = _tramites(ficha)
    cambios = [{**t, "antes": antes[t["tramite"]]} for t in tramites
               if t["aplica"] != antes[t["tramite"]] and t["aplica"] != "falta un dato"]

    hechos = {
        "anotados": [{"dato": CAMPOS[e.campo].etiqueta, "valor": mostrar(convertir(e.campo, e.valor)),
                      "fuente": e.fuente} for e in anotados],
        "deducidos": [{"dato": CAMPOS[k].etiqueta, "valor": mostrar(deduc[k][0]), "como": deduc[k][1]}
                      for k in avisar],
        "datos_en_conflicto": [CAMPOS[c].etiqueta for c in ficha.conflictos()],
        "preguntas_pendientes": preguntas,
        "ficha_vacia": not ficha.datos,
        "ficha_completa": bool(ficha.datos) and not preguntas and not ficha.conflictos(),
        "ficha_actual": {CAMPOS[c].etiqueta: mostrar(d.valor) for c, d in ficha.datos.items()},
        "tramites_que_cambiaron_con_este_mensaje": cambios,
        "tramites": tramites,
    }

    texto = None
    if llm_configurado():
        try:
            texto = _redactar(mensaje or "", historial or [], hechos)
        except Exception:  # la demo sigue aunque el LLM falle
            texto = None
    if not texto:
        texto = _texto_fijo(hechos)
        redaccion = "texto fijo"
    else:
        redaccion = "llm"
    return texto + _pie(hechos, metodo, redaccion)


# ---------------------------------------------------------------- decisiones del código
_GENERICOS = {"direccion", "comuna", "rol_sii", "uso", "pisos", "superficie_construida_m2"}


def _preguntas(ficha: Ficha, deduc: dict, maximo: int = 2) -> list[str]:
    """Primero lo que impide decidir si un trámite aplica; después lo que falta del proyecto."""
    if not ficha.datos:
        return []  # ficha vacía: se invita a describir el proyecto, no se interroga dato por dato
    preguntas, usadas = [], set()
    for c in plan(ficha):
        if c.aplica is None:
            for k in c.falta:
                if k in _GENERICOS:  # identifican el proyecto, no deciden si el trámite aplica
                    continue
                if k not in deduc and k not in usadas:
                    usadas.add(k)
                    preguntas.append(f"Para saber si aplica **{c.tramite}** ({c.organismo}): {CAMPOS[k].pregunta}")
    for k in ficha.faltantes("proyecto"):
        if k not in deduc and k not in usadas:
            usadas.add(k)
            preguntas.append(CAMPOS[k].pregunta)
    return preguntas[:maximo]


def _tramites(ficha: Ficha) -> list[dict]:
    """Qué trámites aplican y por qué, según las reglas (no el modelo)."""
    from .motor import evaluar
    from .plantilla import cargar

    salida = []
    for n in cargar().tramites():
        aplica, motivo = evaluar(n, ficha)
        salida.append({"tramite": n.nombre, "organismo": n.organismo,
                       "aplica": {True: "sí", False: "no", None: "falta un dato"}[aplica],
                       "motivo": motivo, "plazo": n.plazo or ""})
    return salida


# ---------------------------------------------------------------- redacción
_VOZ = """Eres el agente titular de "Trámites", un gestor de permisos de edificación en Chile.
Conversas con el encargado de un proyecto inmobiliario (arquitecto o inmobiliaria). Tu trabajo es
armar la ficha del proyecto y explicar qué trámites necesita.

Cómo hablas:
- Español de Chile, de tú, cercano y profesional. Frases cortas. Nada de relleno.
- Máximo unas 110 palabras. Usa listas solo si ayudan.
- Si el usuario saluda o conversa, responde con naturalidad y dile qué necesitas para avanzar.
- Si pregunta algo sobre trámites, explícalo con los motivos y plazos de HECHOS.

Reglas que no puedes romper:
- Usa SOLO la información de HECHOS. No inventes trámites, normas, plazos, montos ni datos del proyecto.
  Si te preguntan algo que no está en HECHOS, dilo con honestidad y ofrece averiguarlo después.
- No repitas uno por uno los datos anotados: el sistema los lista al final de tu mensaje.
  Puedes mencionarlos en una frase ("anoté lo principal del edificio").
- Si hay "deducidos", cuéntalos con el número y cómo se calculó, e invita a corregir si hay dato real.
- Si hay "datos_en_conflicto", pide elegir el correcto en la pestaña Ficha.
- Si "ficha_vacia" es verdadero, en vez de preguntar dato por dato invita a describir el proyecto
  con sus palabras (dirección, comuna, pisos, viviendas, superficies) o a subir la memoria en PDF.
- Si hay "tramites_que_cambiaron_con_este_mensaje", destaca los que ahora aplican (y los que dejaron
  de aplicar) con su motivo en pocas palabras. Si son muchos (primer mensaje), resume: cuántos aplican
  y nombra solo los más relevantes (SEA, CMN, IMIV, DGA, SERVIU) que apliquen.
- Si hay "preguntas_pendientes", hazlas todas (son máximo dos), conservando su sentido.
  No pidas ningún otro dato fuera de esas preguntas.
- Si "ficha_completa" es verdadero, invita a revisar la ficha y pulsar "Confirmar ficha y arrancar trámites".
- Nunca digas que enviaste algo a un organismo: nada se envía sin aprobación del usuario."""


def _redactar(mensaje: str, historial: list[dict], hechos: dict) -> str:
    from openai import OpenAI

    cliente = OpenAI(base_url=os.environ["VELUM_BASE_URL"],
                     api_key=os.getenv("VELUM_API_KEY") or "sin-clave")
    previos = [{"role": "user" if m["rol"] == "user" else "assistant", "content": _sin_pie(m["texto"])}
               for m in historial[-8:]]
    respuesta = cliente.chat.completions.create(
        model=os.environ["VELUM_MODEL"],
        temperature=0.4,
        messages=[{"role": "system", "content": _VOZ}, *previos,
                  {"role": "user", "content": f"{mensaje}\n\nHECHOS (del sistema, no del usuario):\n"
                                              + json.dumps(hechos, ensure_ascii=False, indent=1)}],
    )
    return (respuesta.choices[0].message.content or "").strip()


def _texto_fijo(h: dict) -> str:
    lineas = ["Anoté los datos nuevos." if h["anotados"] else "No encontré datos nuevos del proyecto en eso."]
    if h["ficha_vacia"]:
        lineas.append("Cuéntame el proyecto con tus palabras (dirección, comuna, pisos, viviendas, superficies) o sube la memoria en PDF.")
    if h["datos_en_conflicto"]:
        lineas.append("Hay datos que no calzan entre fuentes: " + ", ".join(h["datos_en_conflicto"])
                      + ". Elige el correcto en la ficha.")
    for d in h["deducidos"]:
        lineas.append(f"Deduje **{d['dato']}**: {d['valor']} ({d['como']}).")
    lineas += h["preguntas_pendientes"]
    if h["ficha_completa"]:
        lineas.append("Con esto la ficha está completa. Revísala y confírmala.")
    return "\n\n".join(lineas)


_MARCA_PIE = "\n\n---\n"


def _pie(h: dict, metodo: str, redaccion: str) -> str:
    """Lo verificable lo escribe el código, no el modelo."""
    partes = []
    if h["anotados"]:
        fuentes = {a["fuente"] for a in h["anotados"]}
        if len(fuentes) == 1:
            partes.append("**Anoté:** " + " · ".join(f"{a['dato']}: {a['valor']}" for a in h["anotados"])
                          + f" _({fuentes.pop()})_")
        else:
            partes.append("**Anoté:** " + " · ".join(f"{a['dato']}: {a['valor']} _({a['fuente']})_"
                                                     for a in h["anotados"]))
    partes.append(f"_Extracción: {metodo} · Redacción: {redaccion}_")
    return _MARCA_PIE + "\n\n".join(partes)


def _sin_pie(texto: str) -> str:
    return texto.split(_MARCA_PIE)[0]
