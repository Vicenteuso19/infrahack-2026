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
import re
import os
from typing import Callable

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
              historial: list[dict] | None = None, directos: list[Extraido] | None = None,
              confirmada: bool = False, contexto: dict | None = None, pospuestos: list[str] | None = None,
              terreno: Callable[[Ficha], dict] | None = None, redactar: bool = True) -> dict:
    """Registra lo extraído en la ficha y devuelve el mensaje del agente titular.

    mensaje: lo que escribió el usuario (o una descripción, si subió un PDF).
    historial: mensajes anteriores [{rol, texto}], para que la conversación tenga hilo.
    directos: respuestas ya estructuradas (botones Sí/No), que no pasan por la extracción.
    confirmada: con la ficha confirmada y el grafo oficial solo se completan datos vacíos que no
    cambian qué trámites aplican; lo demás vuelve en «no_aplicados» y el agente lo explica.
    contexto: estado de los trámites y observaciones, para responder preguntas sobre el avance.
    terreno(ficha): revisa las capas públicas con la ficha ya actualizada; devuelve
    {"extraidos": [Extraido], "resumen": dict | None}. Corre antes de armar las preguntas, para no
    preguntar lo que el mapa ya respondió.
    redactar=False: texto fijo, sin esperar al LLM (la demo del escenario).
    Devuelve {"rol", "texto", "anotados", "deducidos", "tramites", "preguntas", "conflictos", "meta"}.
    """
    antes = {t["id"]: t["aplica"] for t in _tramites(ficha)}
    extraidos, metodo = extraer(fragmentos) if fragmentos else ([], "respuesta directa")
    extraidos = [*(directos or []), *extraidos]
    # La pregunta de texto que quedó abierta: «ES 3321-7» responde a esa pregunta aunque no diga «rol».
    pendiente = _pregunta_de_texto(historial)
    if pendiente and pendiente not in {e.campo for e in extraidos}:
        directo = _respuesta_en_contexto(pendiente, mensaje)
        if directo:
            extraidos.append(directo)
    no_aplicados: list[dict] = []
    if confirmada:
        extraidos, no_aplicados = _solo_completar(ficha, extraidos)
    anotados = [e for e in extraidos if ficha.registrar(e.campo, e.valor, e.fuente, e.cita)]
    if confirmada:
        ficha.confirmada = True  # completar un dato vacío no deshace la confirmación
    revision = terreno(ficha) if terreno and not confirmada else {}
    anotados += [e for e in revision.get("extraidos", []) if ficha.registrar(e.campo, e.valor, e.fuente, e.cita)]
    deduc = deducidos(ficha)
    nuevos = {e.campo for e in anotados}
    avisar = [k for k in deduc if (k == "flujo_hora_punta_veh" and "viviendas" in nuevos)
              or (k == "zona_saturada" and "comuna" in nuevos)]
    # Respuesta a una pregunta de texto sin el dato («sí», «ni idea»): es una intención, no un dato.
    intencion = _intencion(mensaje) if pendiente and not extraidos else None
    if pendiente and not extraidos and intencion != "si" and _veces_preguntado(historial, pendiente) >= 2:
        intencion = intencion or "insiste"  # ya se preguntó dos veces seguidas: no se vuelve a preguntar
    omitir = set(pospuestos or []) | ({pendiente} if intencion in ("no", "insiste") else set())
    preguntas = _preguntas(ficha, deduc, omitir=omitir)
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
        "no_aplicados": no_aplicados,
    }
    hechos = {
        "datos_anotados": [f"{a['dato']}: {a['valor']}" for a in tarjetas["anotados"]],
        "deducidos": [{"dato": d["dato"], "valor": d["valor"], "como": d["como"]} for d in tarjetas["deducidos"]],
        "datos_en_conflicto": tarjetas["conflictos"],
        "preguntas_pendientes": [p["texto"] for p in preguntas],
        "ficha_vacia": not ficha.datos,
        "ficha_completa": bool(ficha.datos) and not preguntas and not ficha.conflictos() and not confirmada,
        "ficha_confirmada": confirmada,
        "aviso_plantilla": _aviso_plantilla(ficha),
        "terreno_revisado": revision.get("resumen"),
        "dato_pospuesto": CAMPOS[pendiente].etiqueta if intencion in ("no", "insiste") else None,
        "datos_no_aplicados": no_aplicados,
        **({"avance": contexto} if contexto else {}),
        "ficha_actual": {CAMPOS[c].etiqueta: mostrar(d.valor) for c, d in ficha.datos.items()},
        "tramites_que_cambiaron_con_este_mensaje": [
            {"tramite": t["tramite"], "organismo": t["organismo"], "ahora_aplica": t["aplica"], "motivo": t["motivo"]}
            for t in cambios],
        "tramites": [{k: t[k] for k in ("tramite", "organismo", "aplica", "motivo", "plazo")} for t in tramites],
    }

    texto, redaccion = None, "llm"
    if intencion == "si":
        texto, redaccion = (f"Perfecto. Escríbelo aquí abajo, por ejemplo: «{CAMPOS[pendiente].etiqueta}: "
                            f"{_EJEMPLO.get(pendiente, '…')}»."), "texto fijo"
        preguntas = [p for p in preguntas if p["clave"] != pendiente]
    if texto is None and redactar and llm_configurado():
        try:
            texto = _redactar(mensaje or "", historial or [], hechos)
        except Exception:  # la demo sigue aunque el LLM falle
            texto = None
    if not texto:
        texto, redaccion = _texto_fijo(hechos), "texto fijo"
    tarjetas["preguntas"] = preguntas
    if intencion in ("no", "insiste"):
        tarjetas["posponer"] = pendiente
    return {"rol": "assistant", "texto": texto, **tarjetas,
            "completa": hechos["ficha_completa"], "meta": {"extraccion": metodo, "redaccion": redaccion}}


def _aviso_plantilla(ficha: Ficha) -> str | None:
    """La plantilla de trámites es de vivienda: si el destino es otro, hay que decirlo."""
    uso = ficha.valor("uso")
    if not uso or uso in ("residencial", "habitacional", "vivienda", "mixto"):
        return None
    return (f"El destino es «{uso}», pero la plantilla de trámites es de edificación residencial: "
            "revisa que los trámites calcen con tu proyecto.")


def _solo_completar(ficha: Ficha, extraidos: list[Extraido]) -> tuple[list[Extraido], list[dict]]:
    """Con la ficha confirmada: deja pasar los datos vacíos que no cambian el grafo oficial."""
    from .motor import aplicables, indecisos

    def grafo(f: Ficha):
        return aplicables(f), indecisos(f)

    prueba = Ficha.desde_dict(ficha.a_dict())
    oficial = grafo(prueba)
    ok, no = [], []
    for e in extraidos:
        if e.campo not in CAMPOS:
            continue
        try:
            valor = convertir(e.campo, e.valor)
        except ValueError:
            continue
        etiqueta, actual = CAMPOS[e.campo].etiqueta, ficha.datos.get(e.campo)
        if actual is not None:
            if actual.valor != valor:
                no.append({"dato": etiqueta, "valor": mostrar(valor), "confirmado": mostrar(actual.valor),
                           "motivo": "ya está confirmado; cambiarlo todavía no se puede (vendrá con los cambios registrados)"})
            continue
        respaldo = prueba.a_dict()
        prueba.registrar(e.campo, e.valor, e.fuente, e.cita)
        if grafo(prueba) != oficial:
            prueba = Ficha.desde_dict(respaldo)
            no.append({"dato": etiqueta, "valor": mostrar(valor), "confirmado": None,
                       "motivo": "cambiaría qué trámites aplican y el grafo ya es oficial: habría que reiniciar el proyecto"})
            continue
        ok.append(e)
    return ok, no


def respuesta_directa(clave: str, valor: bool, pregunta: str) -> Extraido:
    """Lo que el usuario contestó con un botón: entra a la ficha con la pregunta como cita."""
    return Extraido(clave, valor, "conversación", f"{pregunta} → {'Sí' if valor else 'No'}")


# ---------------------------------------------------------------- decisiones del código
_GENERICOS = {"direccion", "comuna", "rol_sii", "uso", "pisos", "superficie_construida_m2"}


_EJEMPLO = {"rol_sii": "1234-56", "flujo_hora_punta_veh": "120 veh/h", "direccion": "Avenida Brasil 1450",
            "comuna": "Santiago", "uso": "residencial", "pisos": "18", "viviendas": "320", "estacionamientos": "140",
            "superficie_construida_m2": "21.800 m2", "superficie_terreno_m2": "2.350 m2"}
_NO = re.compile(r"\b(?:no\s+lo\s+tengo|no\s+tengo|ni\s+idea|no\s+(?:lo\s+)?s[eé]|lo\s+(?:busco|reviso|veo|confirmo)|"
                 r"despu[eé]s|m[aá]s\s+tarde|a\s+mano|a[uú]n\s+no|no\s+lo\s+(?:registres|anotes)|sigue\s+no\s+m[aá]s|"
                 r"s[aá]ltal[oa]|om[ií]tel[oa]|para\s+qu[eé]\s+(?:lo\s+)?(?:necesitas|quieres|sirve)|ya\s+te\s+(?:lo\s+)?dije|"
                 r"no\s+importa|d[eé]jalo|pendiente|no\s+aplica)\b|^\s*no+\s*[.!]*\s*$", re.IGNORECASE)
_SI = re.compile(r"^\s*(?:s[ií]+|ok(?:ay|a)?|dale|claro|ya|bueno|tengo|lo\s+tengo|s[ií],?\s+lo\s+tengo|perfecto|listo)"
                 r"\s*[.!,]*\s*$", re.IGNORECASE)


def _pregunta_de_texto(historial: list[dict] | None) -> str | None:
    """La pregunta de texto (no sí/no) que el agente hizo en su último mensaje, si hubo una."""
    ultimo = next((m for m in reversed(historial or []) if m.get("rol") == "assistant"), None)
    return next((p["clave"] for p in (ultimo or {}).get("preguntas", []) if p.get("tipo") != "bool"), None)


def _intencion(mensaje: str | None) -> str | None:
    """«sí» sin el dato, o «no lo tengo» dicho de cualquier forma («ni idea, lo busco después»)."""
    t = (mensaje or "").strip()
    if not t or re.search(r"\d", t):
        return None
    if _NO.search(t):
        return "no"
    return "si" if _SI.match(t) else None


def _veces_preguntado(historial: list[dict] | None, clave: str) -> int:
    """Cuántos mensajes seguidos del agente, desde el último, preguntaron por ese dato."""
    n = 0
    for m in reversed(historial or []):
        if m.get("rol") != "assistant":
            continue
        if any(p.get("clave") == clave for p in m.get("preguntas", [])):
            n += 1
        else:
            break
    return n


def _respuesta_en_contexto(clave: str, mensaje: str | None) -> Extraido | None:
    """El dato que responde a la pregunta abierta, aunque no lo nombre («ES 3321-7», «unos 120»)."""
    t = mensaje or ""
    valor = None
    if clave == "rol_sii":
        m = re.search(r"(\d{1,5})\s*(?:-|guion|guión)\s*(\d{1,3}|k)\b", t, re.IGNORECASE)
        valor = f"{m.group(1)}-{m.group(2).upper()}" if m else None
    elif CAMPOS[clave].tipo in (int, float):
        numeros = re.findall(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?", t)
        valor = numeros[0] if len(numeros) == 1 else None
    if valor is None:
        return None
    return Extraido(clave, valor, "conversación", f"{CAMPOS[clave].pregunta} → {t.strip()}")


def _preguntas(ficha: Ficha, deduc: dict, maximo: int = 2, omitir: set[str] | None = None) -> list[dict]:
    """Primero lo que impide decidir si un trámite aplica; después lo que falta del proyecto."""
    if not ficha.datos:
        return []  # ficha vacía: se invita a describir el proyecto, no se interroga dato por dato
    preguntas, usadas = [], set(omitir or ())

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
- Si hay "dato_pospuesto", di que lo dejas pendiente y que no lo vuelves a preguntar (se completa después en la
  ficha o escribiéndolo). Si el usuario preguntó para qué sirve, explícalo en una frase antes.
- Si hay "aviso_plantilla", dilo en una frase: los trámites salen de una plantilla residencial.
- Si hay "terreno_revisado", di en una frase que revisaste el terreno en los mapas oficiales y lo
  principal: si está en zona típica (con su nombre) y la zona del plan regulador. Si trae "avisos",
  menciona el más importante (sobre todo si el destino no calza con los usos permitidos).
- Si "ficha_confirmada" es verdadero, los trámites ya están en curso: no invites a confirmar. Solo se
  anotan datos que faltaban. Si hay "datos_no_aplicados", di cuáles no anotaste, con su valor confirmado
  y el motivo, en pocas palabras. Si preguntan por el avance, responde con "avance" (estado de cada
  trámite y observaciones pendientes).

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
    if h.get("dato_pospuesto"):
        lineas.append(f"Dejo {h['dato_pospuesto'].lower()} pendiente y no te lo vuelvo a preguntar; "
                      "lo puedes completar después en la ficha o escribiéndomelo.")
    if h.get("aviso_plantilla"):
        lineas.append(h["aviso_plantilla"])
    if h.get("terreno_revisado"):
        r = h["terreno_revisado"]
        partes = [r["zona_tipica"]] if r.get("zona_tipica") else []
        if r.get("zona_prc"):
            partes.append(f"zona del plan regulador: {r['zona_prc']}")
        lineas.append("Revisé el terreno en los mapas oficiales" + (f" ({'; '.join(partes)})." if partes else "."))
        lineas += r.get("avisos", [])[:1]
    for n in h.get("datos_no_aplicados", []):
        lineas.append(f"No anoté {n['dato']} = {n['valor']}"
                      + (f" (la ficha confirmada dice {n['confirmado']})" if n["confirmado"] else "")
                      + f": {n['motivo']}.")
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
