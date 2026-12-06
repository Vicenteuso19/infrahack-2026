"""Agente titular: el único que conversa con el encargado del proyecto.

Reparto de responsabilidades:
1. El LLM extrae datos con cita literal (extraccion.py); el código los valida y registra.
2. El código decide qué se anotó, qué se dedujo, qué trámites cambiaron y qué preguntar.
   Eso viaja como tarjetas estructuradas que la web dibuja (verificable, no lo escribe el modelo).
3. El LLM redacta solo el texto conversacional, con los hechos que le entrega el código.
   Si el LLM no está o falla, se usa un texto fijo.
"""
from __future__ import annotations

import json
import os

from .extraccion import Extraido, Fragmento, extraer, llm_configurado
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
              historial: list[dict] | None = None, directos: list[Extraido] | None = None) -> dict:
    """Registra lo extraído en la ficha y devuelve el mensaje del agente titular.

    mensaje: lo que escribió el usuario (o una descripción, si subió un PDF).
    historial: mensajes anteriores [{rol, texto}], para que la conversación tenga hilo.
    directos: respuestas ya estructuradas (botones Sí/No), que no pasan por la extracción.
    Devuelve {"rol", "texto", "anotados", "deducidos", "tramites", "preguntas", "conflictos", "meta"}.
    """
    antes = {t["id"]: t["aplica"] for t in _tramites(ficha)}
    extraidos, metodo = extraer(fragmentos) if fragmentos else ([], "respuesta directa")
    extraidos = [*(directos or []), *extraidos]
    anotados = [e for e in extraidos if ficha.registrar(e.campo, e.valor, e.fuente, e.cita)]
    deduc = deducidos(ficha)
    nuevos = {e.campo for e in anotados}
    avisar = [k for k in deduc if (k == "flujo_hora_punta_veh" and "viviendas" in nuevos)
              or (k == "zona_saturada" and "comuna" in nuevos)]
    preguntas = _preguntas(ficha, deduc)
    tramites = _tramites(ficha)
    cambios = [{**t, "antes": antes[t["id"]]} for t in tramites
               if t["aplica"] != antes[t["id"]] and t["aplica"] != "falta un dato"]

    tarjetas = {
        "anotados": [{"clave": e.campo, "dato": CAMPOS[e.campo].etiqueta, "unidad": CAMPOS[e.campo].unidad,
                      "valor": mostrar(convertir(e.campo, e.valor)), "fuente": e.fuente, "cita": e.cita}
                     for e in anotados],
        "deducidos": [{"clave": k, "dato": CAMPOS[k].etiqueta, "unidad": CAMPOS[k].unidad,
                       "valor": mostrar(deduc[k][0]), "como": deduc[k][1]} for k in avisar],
        "tramites": {
            "activados": [_chip(t) for t in cambios if t["aplica"] == "sí"],
            "descartados": [_chip(t) for t in cambios if t["aplica"] == "no"],
        },
        "preguntas": preguntas,
        "conflictos": [CAMPOS[c].etiqueta for c in ficha.conflictos()],
    }
    hechos = {
        "datos_anotados": [f"{a['dato']}: {a['valor']}" for a in tarjetas["anotados"]],
        "deducidos": [{"dato": d["dato"], "valor": d["valor"], "como": d["como"]} for d in tarjetas["deducidos"]],
        "datos_en_conflicto": tarjetas["conflictos"],
        "preguntas_pendientes": [p["texto"] for p in preguntas],
        "ficha_vacia": not ficha.datos,
        "ficha_completa": bool(ficha.datos) and not preguntas and not ficha.conflictos(),
        "ficha_actual": {CAMPOS[c].etiqueta: mostrar(d.valor) for c, d in ficha.datos.items()},
        "tramites_que_cambiaron_con_este_mensaje": [
            {"tramite": t["tramite"], "organismo": t["organismo"], "ahora_aplica": t["aplica"], "motivo": t["motivo"]}
            for t in cambios],
        "tramites": [{k: t[k] for k in ("tramite", "organismo", "aplica", "motivo", "plazo")} for t in tramites],
    }

    texto, redaccion = None, "llm"
    if llm_configurado():
        try:
            texto = _redactar(mensaje or "", historial or [], hechos)
        except Exception:  # la demo sigue aunque el LLM falle
            texto = None
    if not texto:
        texto, redaccion = _texto_fijo(hechos), "texto fijo"
    return {"rol": "assistant", "texto": texto, **tarjetas,
            "completa": hechos["ficha_completa"], "meta": {"extraccion": metodo, "redaccion": redaccion}}


def respuesta_directa(clave: str, valor: bool, pregunta: str) -> Extraido:
    """Lo que el usuario contestó con un botón: entra a la ficha con la pregunta como cita."""
    return Extraido(clave, valor, "conversación", f"{pregunta} → {'Sí' if valor else 'No'}")


# ---------------------------------------------------------------- decisiones del código
_GENERICOS = {"direccion", "comuna", "rol_sii", "uso", "pisos", "superficie_construida_m2"}


def _preguntas(ficha: Ficha, deduc: dict, maximo: int = 2) -> list[dict]:
    """Primero lo que impide decidir si un trámite aplica; después lo que falta del proyecto."""
    if not ficha.datos:
        return []  # ficha vacía: se invita a describir el proyecto, no se interroga dato por dato
    preguntas, usadas = [], set()

    def agregar(k: str, para: str | None):
        usadas.add(k)
        preguntas.append({"clave": k, "texto": CAMPOS[k].pregunta, "para": para,
                          "tipo": CAMPOS[k].tipo.__name__})

    for c in plan(ficha):
        if c.aplica is None:
            for k in c.falta:
                if k in _GENERICOS:  # identifican el proyecto, no deciden si el trámite aplica
                    continue
                if k not in deduc and k not in usadas:
                    agregar(k, f"{c.tramite} ({c.organismo})")
    for k in ficha.faltantes("proyecto"):
        if k not in deduc and k not in usadas:
            agregar(k, None)
    return preguntas[:maximo]


def _tramites(ficha: Ficha) -> list[dict]:
    """Qué trámites aplican y por qué, según las reglas (no el modelo)."""
    from .motor import evaluar
    from .plantilla import cargar

    salida = []
    for n in cargar().tramites():
        aplica, motivo = evaluar(n, ficha)
        salida.append({"id": n.id, "tramite": n.nombre, "organismo": n.organismo,
                       "aplica": {True: "sí", False: "no", None: "falta un dato"}[aplica],
                       "motivo": motivo, "plazo": n.plazo or ""})
    return salida


def _chip(t: dict) -> dict:
    return {"id": t["id"], "tramite": t["tramite"], "organismo": t["organismo"], "motivo": t["motivo"]}


# ---------------------------------------------------------------- redacción
_VOZ = """Eres el agente titular de "Trámites", un gestor de permisos de edificación en Chile.
Conversas con el encargado de un proyecto inmobiliario (arquitecto o inmobiliaria). Tu trabajo es
armar la ficha del proyecto y explicar qué trámites necesita.

Debajo de tu mensaje, la pantalla ya muestra en tarjetas: los datos anotados, los deducidos (con su
cálculo), los trámites que se activaron o descartaron y las preguntas pendientes (con botones).
Por eso tu texto es solo la parte conversacional.

Cómo hablas:
- Español de Chile, de tú, cercano y profesional. Sin relleno ni saludos repetidos.
- Normalmente 1 a 3 frases (máximo 50 palabras), sin listas ni viñetas.
- Si el usuario hace una pregunta (por qué aplica algo, plazos, qué es un trámite), respóndela bien
  con los motivos y plazos de HECHOS; ahí puedes usar hasta 110 palabras.
- Si el usuario saluda o conversa, responde con naturalidad.

Qué decir:
- Resume en una frase lo que pasó (p. ej. "Anoté lo principal del edificio") sin repetir valores.
- Si se activó un trámite importante (SEA, CMN, IMIV, DGA, SERVIU), menciónalo con su razón en pocas palabras.
- Si hay "deducidos", di en media frase que dedujiste algo y que lo puede corregir.
- Si hay "datos_en_conflicto", pide elegir el correcto en la pestaña Ficha.
- Si hay "preguntas_pendientes", cierra con algo como "Me faltan un par de cosas:" SIN escribir
  las preguntas (aparecen abajo con botones).
- Si "ficha_vacia" es verdadero, invita a describir el proyecto con sus palabras (dirección, comuna,
  pisos, viviendas, superficies) o a subir la memoria en PDF.
- Si "ficha_completa" es verdadero, invita a revisar la ficha y pulsar "Confirmar ficha y arrancar trámites".

Reglas que no puedes romper:
- Usa SOLO la información de HECHOS. No inventes trámites, normas, plazos, montos ni datos del proyecto.
  Si te preguntan algo que no está en HECHOS, dilo con honestidad.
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
    if h["ficha_vacia"]:
        return ("Cuéntame el proyecto con tus palabras (dirección, comuna, pisos, viviendas, superficies) "
                "o sube la memoria en PDF.")
    lineas = ["Listo, actualicé la ficha." if h["datos_anotados"] else "No encontré datos nuevos del proyecto en eso."]
    if h["datos_en_conflicto"]:
        lineas.append("Hay datos que no calzan entre fuentes: elige el correcto en la pestaña Ficha.")
    if h["preguntas_pendientes"]:
        lineas.append("Me faltan un par de cosas:")
    elif h["ficha_completa"]:
        lineas.append("La ficha está completa. Revísala y confírmala.")
    return " ".join(lineas)


def _sin_pie(texto: str) -> str:
    """Los mensajes antiguos traían un pie con lo anotado; no se le reenvía al modelo."""
    return texto.split("\n\n---\n")[0]
