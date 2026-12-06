"""Observaciones de los organismos como puntos concretos que se responden uno a uno.

Una observación es lo que el organismo pide cambiar para volver a ingresar: cada punto tiene su
texto, la página donde lo dice, los datos de la ficha que afecta y la respuesta del titular. Con
todos los puntos resueltos se puede volver a enviar, y la carpeta suma la «Respuesta a observaciones».

origen: «real» (sale de un documento público, con página), «ejemplo» (observación típica para la
demo) o «manual» (la escribió quien simula al organismo).
"""
from __future__ import annotations

import uuid
from datetime import date

from .ficha import CAMPOS, Ficha

ORIGENES = {"real", "ejemplo", "manual"}

# Observaciones típicas por trámite, para simular al organismo en la demo. Son ilustrativas:
# la interfaz las marca como «ejemplo». (texto, datos de la ficha que afecta, qué hacer)
EJEMPLOS: dict[str, list[tuple[str, list[str], str]]] = {
    "cip": [("Acreditar el rol de avalúo del predio con un certificado del SII.", ["rol_sii"],
             "Adjuntar el certificado de avalúo fiscal o corregir el rol en la ficha.")],
    "imiv": [("Recalcular el flujo vehicular en hora punta con la tasa de generación del proyecto, no con una tasa estimada.",
              ["flujo_hora_punta_veh", "viviendas"], "Declarar el flujo calculado por el ingeniero de tránsito."),
             ("Incluir el plano de accesos con radios de giro y distancia a la esquina.", [],
              "Agregar el plano al expediente del SEIM.")],
    "sea": [("Aclarar las superficies declaradas: no coinciden entre los antecedentes del proyecto.",
             ["superficie_construida_m2"], "Elegir el valor correcto y explicar la diferencia."),
            ("Actualizar las fechas estimadas de inicio y término de cada fase.", [],
             "Indicar las fechas de construcción y operación.")],
    "cmn": [("Acompañar fotomontajes del proyecto inserto en la zona típica.", ["pisos"],
             "Agregar vistas desde el espacio público con la altura real.")],
    "factibilidad": [("Indicar la dotación de agua potable por vivienda y el caudal máximo.", ["viviendas"],
                      "Completar el cálculo de demanda.")],
    "proy_sanitario": [("El trazado del alcantarillado no coincide con el certificado de factibilidad.", [],
                        "Ajustar el punto de empalme al indicado por la sanitaria.")],
    "anteproyecto": [("El cuadro de superficies no coincide con la planimetría.", ["superficie_construida_m2"],
                      "Corregir el cuadro o los planos para que calcen.")],
    "permiso": [("Falta el informe favorable del revisor independiente.", [],
                 "Adjuntar el informe firmado (formulario 15-1)."),
                ("El cuadro de superficies no coincide con la planimetría.", ["superficie_construida_m2"],
                 "Corregir el cuadro o los planos para que calcen.")],
    "serviu": [("El perfil transversal de la calzada está incompleto.", ["abre_vias"],
                "Completar el perfil con soleras, veredas y pendientes.")],
    "aporte": [("El cálculo del aporte usa una densidad distinta a la del proyecto.", ["viviendas", "superficie_terreno_m2"],
                "Recalcular con las viviendas y la superficie de terreno de la ficha.")],
    "te1": [("Falta el cuadro de cargas de los servicios comunes.", [], "Agregar el cuadro de cargas firmado.")],
    "recepcion": [("Falta el certificado de recepción de las obras de pavimentación.", [],
                   "Adjuntar el certificado del SERVIU.")],
}
GENERICO = [("Falta un antecedente del checklist de ingreso.", [], "Revisar el checklist y adjuntar lo que falta.")]


def ejemplos(nodo: str) -> list[dict]:
    return [{"texto": t, "afecta": a, "que_hacer": q} for t, a, q in EJEMPLOS.get(nodo, GENERICO)]


def punto(texto: str, afecta: list[str] | None = None, que_hacer: str | None = None,
          numero: str | None = None, pagina: int | None = None, id: str | None = None) -> dict:
    texto = (texto or "").strip()
    if not texto:
        raise ValueError("Cada punto de la observación necesita un texto.")
    afecta = [a for a in (afecta or []) if a in CAMPOS]
    return {"id": id or uuid.uuid4().hex[:6], "numero": numero, "texto": texto, "pagina": pagina,
            "afecta": afecta, "que_hacer": que_hacer, "respuesta": None, "resuelto": False}


def nueva(nodo: str, puntos: list[dict], origen: str = "manual", documento: str | None = None,
          referencia: str | None = None, fecha: str | None = None, id: str | None = None) -> dict:
    if origen not in ORIGENES:
        raise ValueError(f"origen desconocido: {origen}")
    if not puntos:
        raise ValueError("Indica qué observó el organismo: al menos un punto.")
    return {"id": id or uuid.uuid4().hex[:8], "nodo": nodo, "origen": origen, "documento": documento,
            "referencia": referencia, "fecha": fecha or date.today().isoformat(), "puntos": puntos}


def ultima(observaciones: list[dict], nodo: str) -> dict | None:
    return next((o for o in reversed(observaciones) if o["nodo"] == nodo), None)


def pendientes(observaciones: list[dict], nodo: str) -> int:
    o = ultima(observaciones, nodo)
    return sum(not p["resuelto"] for p in o["puntos"]) if o else 0


def responder(observaciones: list[dict], obs: str, pid: str, respuesta: str | None, resuelto: bool) -> None:
    o = next((x for x in observaciones if x["id"] == obs), None)
    p = next((x for x in o["puntos"] if x["id"] == pid), None) if o else None
    if p is None:
        raise KeyError("Ese punto de observación no existe.")
    respuesta = (respuesta or "").strip() or None
    if resuelto and not respuesta:
        raise ValueError("Escribe cómo se resolvió el punto antes de marcarlo resuelto.")
    p["respuesta"], p["resuelto"] = respuesta, resuelto


def _publica(o: dict, ficha: Ficha) -> dict:
    """Lo que ve la web: cada dato afectado con su valor actual y si tiene un conflicto abierto."""
    from .titular import mostrar  # evita import circular
    conflictos = set(ficha.conflictos())
    puntos = []
    for p in o["puntos"]:
        afecta = []
        for clave in p["afecta"]:
            d = ficha.datos.get(clave)
            afecta.append({"clave": clave, "etiqueta": CAMPOS[clave].etiqueta, "unidad": CAMPOS[clave].unidad,
                           "valor": mostrar(d.valor) if d else None,
                           "conflicto": clave in conflictos})
        puntos.append({**p, "afecta": afecta})
    return {**o, "puntos": puntos, "resueltos": sum(p["resuelto"] for p in o["puntos"]), "total": len(o["puntos"])}


def documento_respuesta(o: dict, organismo: str) -> dict:
    """La «Respuesta a observaciones» que acompaña el reingreso: cada punto con lo que se hizo."""
    return {"id": "respuesta", "tipo": "respuesta", "titulo": "Respuesta a observaciones",
            "base": f"{'Ref. ' + o['referencia'] + ' · ' if o.get('referencia') else ''}Observación del {o['fecha']}",
            "destinatario": organismo,
            "puntos": [{"numero": p["numero"], "texto": p["texto"], "respuesta": p["respuesta"],
                        "resuelto": p["resuelto"]} for p in o["puntos"]]}


def completar(vista: dict, observaciones: list[dict]) -> bool:
    """Un trámite observado sin puntos (registrado antes de que existieran) recibe los ejemplos de su
    trámite, marcados como «ejemplo», para que nunca se vea una observación vacía. True si agregó alguno."""
    agrego = False
    for n in vista["nodos"]:
        if n["tipo"] == "tramite" and n.get("estado") == "observado" and not ultima(observaciones, n["id"]):
            puntos = [punto(e["texto"], e["afecta"], e["que_hacer"], numero=str(i), id=f"{n['id']}-{i}")
                      for i, e in enumerate(ejemplos(n["id"]), 1)]
            observaciones.append(nueva(n["id"], puntos, "ejemplo", id=f"legado-{n['id']}"))
            agrego = True
    return agrego


def anotar(vista: dict, observaciones: list[dict], ficha: Ficha) -> dict:
    """Suma a cada nodo su última observación, ejemplos para simular y la respuesta en la carpeta."""
    for n in vista["nodos"]:
        if n["tipo"] != "tramite":
            continue
        n["ejemplos_observacion"] = ejemplos(n["id"])
        o = ultima(observaciones, n["id"])
        n["observacion"] = _publica(o, ficha) if o else None
        if o and n.get("carpeta"):
            n["carpeta"]["archivos"].append(documento_respuesta(o, n["organismo"]))
    return vista
