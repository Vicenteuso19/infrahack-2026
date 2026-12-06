"""La carpeta que cada agente deja lista para revisar: qué hizo y qué archivos generó.

Todo sale de la ficha y de la plantilla: cada campo de una solicitud lleva la fuente y la
cita del dato que lo llenó. El código arma los documentos; nadie los envía sin aprobación.
"""
from __future__ import annotations

import re

from .ficha import CAMPOS, Ficha
from .organismos import deducidos
from .plantilla import Nodo, cargar, catalogo

# trámite -> (título del documento, base normativa, campos de la ficha que lo llenan)
FORMULARIOS: dict[str, tuple[str, str, list[str]]] = {
    "cip": ("Solicitud de Certificado de Informaciones Previas", "Formulario 5.1 · LGUC art. 116, OGUC art. 1.4.4",
            ["direccion", "comuna", "rol_sii"]),
    "imiv": ("Ficha resumen para declarar el proyecto en el SEIM", "DS 30/2017 MTT art. 1.2.1",
             ["direccion", "comuna", "uso", "viviendas", "estacionamientos", "superficie_construida_m2",
              "flujo_hora_punta_veh"]),
    "cmn": ("Solicitud de autorización de intervención en zona típica", "Ley 17.288 art. 30; DS 223/2016 art. 21",
            ["direccion", "comuna", "rol_sii", "uso", "pisos", "superficie_construida_m2", "zona_tipica"]),
    "factibilidad": ("Solicitud de certificado de factibilidad sanitaria", "RIDAA, DS MOP 50/2002 art. 14",
                     ["direccion", "comuna", "uso", "pisos", "viviendas"]),
    "proy_sanitario": ("Presentación del proyecto de agua potable y alcantarillado", "RIDAA, DS MOP 50/2002",
                       ["direccion", "comuna", "uso", "pisos", "viviendas"]),
    "sea": ("Ficha resumen de la Declaración de Impacto Ambiental", "DS 40/2012 MMA arts. 3 h.1 y 19",
            ["direccion", "comuna", "uso", "viviendas", "estacionamientos", "superficie_terreno_m2", "zona_saturada"]),
    "aporte": ("Antecedentes para el cálculo del aporte al espacio público", "Ley 20.958; DDU 447",
               ["comuna", "viviendas", "superficie_construida_m2", "superficie_terreno_m2"]),
    "permiso": ("Solicitud de permiso de edificación de obra nueva", "OGUC art. 5.1.6",
                ["direccion", "comuna", "rol_sii", "uso", "pisos", "viviendas", "estacionamientos",
                 "superficie_construida_m2", "superficie_terreno_m2"]),
    "serviu": ("Solicitud de revisión de pavimentación y aguas lluvias", "Ley 8.946 arts. 11 y 77",
               ["direccion", "comuna", "abre_vias", "superficie_terreno_m2"]),
    "dga_cauce": ("Solicitud de modificación de cauce", "Código de Aguas arts. 41 y 171",
                  ["direccion", "comuna", "rol_sii", "intersecta_cauce"]),
    "te1": ("Declaración de instalación eléctrica interior (TE1)", "DS 8/2019 Energía art. 16",
            ["direccion", "comuna", "uso", "viviendas"]),
    "recepcion": ("Solicitud de recepción definitiva de obras", "OGUC art. 5.2.6",
                  ["direccion", "comuna", "rol_sii", "pisos", "viviendas", "superficie_construida_m2"]),
}
CON_CARTA = {"cmn", "sea", "serviu", "dga_cauce"}
TRABAJADO = {"en_curso", "observado", "esperando", "aprobado"}


def _mostrar(valor) -> str:
    from .titular import mostrar  # evita import circular
    return mostrar(valor)


def _campo(clave: str, ficha: Ficha, deduc: dict) -> dict:
    c = CAMPOS[clave]
    d = ficha.datos.get(clave)
    if d is not None:
        return {"clave": clave, "etiqueta": c.etiqueta, "valor": _mostrar(d.valor), "unidad": c.unidad,
                "fuente": d.fuente, "cita": d.cita, "deducido": False}
    if clave in deduc:
        v, como = deduc[clave]
        return {"clave": clave, "etiqueta": c.etiqueta, "valor": _mostrar(v), "unidad": c.unidad,
                "fuente": "deducido", "cita": como, "deducido": True}
    return {"clave": clave, "etiqueta": c.etiqueta, "valor": None, "unidad": c.unidad,
            "fuente": None, "cita": None, "deducido": False}


def _claves(nodo_id: str) -> list[str]:
    return FORMULARIOS.get(nodo_id, ("", "", ["direccion", "comuna", "rol_sii", "uso"]))[2]


def faltantes(nodo_id: str, ficha: Ficha) -> list[str]:
    """Campos de la solicitud del trámite que la ficha no tiene: sin ellos no se envía."""
    deduc = deducidos(ficha)
    return [CAMPOS[k].etiqueta for k in _claves(nodo_id) if _campo(k, ficha, deduc)["valor"] is None]


def _limpiar(t: str) -> str:
    """Línea del catálogo como ítem de checklist; vacía si es una nota interna (base legal, fuentes)."""
    if re.match(r"^(Base|Fuentes?|Vigencia|Canal|Plazos?|Evalúa|No hay formulario|Contenido del certificado|Certificado \(|Después)\b", t):
        return ""
    return re.sub(r"\s*\[(V|P|\?)\]\s*", " ", t).replace("`", "").strip().rstrip(":")


def armar(nodo: Nodo, ficha: Ficha, propuesta: dict | None, estado: str, observaciones: list[str]) -> dict:
    """Carpeta del agente de un trámite. 'borrador' mientras el agente no ha trabajado."""
    titulo, base, claves = FORMULARIOS.get(
        nodo.id, (f"Solicitud: {nodo.nombre}", nodo.catalogo or "", ["direccion", "comuna", "rol_sii", "uso"]))
    deduc = deducidos(ficha)
    campos = [_campo(k, ficha, deduc) for k in claves]
    if estado in ("esperando", "aprobado"):  # ya se envió (casos de ejemplo): el dato existe, pero no en lo cargado
        for c in campos:
            c["no_cargado"] = c["valor"] is None
    llenos = [c for c in campos if c["valor"] is not None]
    faltan = [c["etiqueta"] for c in campos if c["valor"] is None]
    plantilla = cargar()
    recibidos = [{**r, "de": plantilla.nodo(r["de"]).nombre} for r in (propuesta or {}).get("recibidos", [])]
    requisitos = [_limpiar(t) for t in catalogo(nodo.catalogo) if _limpiar(t)]
    borrador = estado not in TRABAJADO

    solicitud = {"id": "solicitud", "tipo": "solicitud", "titulo": titulo, "base": base,
                 "destinatario": nodo.organismo, "canal": nodo.canal, "campos": campos,
                 "adjuntos": [r["documento"] for r in recibidos]}
    items = ([{"texto": titulo, "listo": True, "quien": "agente"}]
             + [{"texto": f"{r['documento']} (de {r['de']})", "listo": r["llego"], "quien": "grafo"} for r in recibidos]
             + [{"texto": t, "listo": False, "quien": "inmobiliaria"} for t in requisitos])
    checklist = {"id": "checklist", "tipo": "checklist", "titulo": f"Checklist de ingreso · {nodo.organismo}",
                 "base": f"docs/fuentes_reales.md § {nodo.catalogo}" if nodo.catalogo else "", "items": items}
    archivos = [solicitud, checklist]
    if nodo.id in CON_CARTA:
        archivos.append(_carta(nodo, ficha, deduc, titulo))

    pasos = [{"texto": "Leí tu ficha: " + (", ".join(c["etiqueta"][0].lower() + c["etiqueta"][1:] for c in llenos) or "sin datos aún"),
              "hecho": not borrador}]
    for r in recibidos:
        pasos.append({"texto": f"{'Recibí' if r['llego'] else 'Espero'} {r['documento']}", "hecho": r["llego"]})
    if requisitos:
        pasos.append({"texto": f"Revisé {len(requisitos)} requisitos del organismo ({nodo.catalogo})", "hecho": not borrador})
    pasos.append({"texto": "Armé la solicitud" + (" y la carta conductora" if nodo.id in CON_CARTA else "")
                  + " y el checklist", "hecho": not borrador})
    for o in observaciones:
        pasos.append({"texto": f"{nodo.organismo} observó: «{o}»", "hecho": True})
    final = {"en_curso": "Esperando tu aprobación", "observado": "Esperando que revises la observación y ajustes la carpeta",
             "esperando": f"Aprobaste la carpeta: ingresada, esperando a {nodo.organismo}",
             "aprobado": f"{nodo.organismo} aprobó"}.get(estado, "Esperando a que me toque")
    pasos.append({"texto": final, "hecho": estado == "aprobado", "actual": True})

    n = len(llenos)
    resumen = {
        "en_curso": f"Preparé la {titulo[0].lower() + titulo[1:]} con {n} datos de tu ficha. Revísala y apruébala.",
        "observado": f"{nodo.organismo} hizo una observación. Revísala, ajusta lo que pida y vuelve a aprobar la carpeta.",
        "esperando": f"La carpeta está ingresada en {nodo.organismo}. Te aviso cuando respondan.",
        "aprobado": f"{nodo.organismo} aprobó el trámite. Su resolución ya pasa a los trámites que la necesitan.",
    }.get(estado, "Borrador con lo que hay hoy en tu ficha. " + (
        "La armo de verdad cuando se aprueben los trámites de los que depende." if ficha.confirmada
        else "La armo de verdad cuando confirmes la ficha."))
    if faltan and estado in ("en_curso", "observado"):
        resumen += f" Falta: {', '.join(faltan).lower()}."
    return {"agente": nodo.agente, "borrador": borrador, "resumen": resumen, "faltan": faltan, "pasos": pasos, "archivos": archivos}


def _carta(nodo: Nodo, ficha: Ficha, deduc: dict, titulo: str) -> dict:
    v = lambda k: _campo(k, ficha, deduc)["valor"] or f"[{CAMPOS[k].etiqueta.lower()}]"  # noqa: E731
    cuerpo = [
        f"Señores {nodo.organismo}:",
        f"Por medio de la presente, venimos en presentar la {titulo.lower()} para el proyecto residencial "
        f"ubicado en {v('direccion')}, comuna de {v('comuna')}, rol SII {v('rol_sii')}.",
        f"El proyecto contempla {v('viviendas')} viviendas en {v('pisos')} pisos, con una superficie construida "
        f"de {v('superficie_construida_m2')} m² sobre un terreno de {v('superficie_terreno_m2')} m².",
        "Se adjuntan los antecedentes indicados en el checklist de ingreso. Quedamos atentos a sus observaciones.",
        "Saluda atentamente,",
        "[Nombre y firma del representante legal]",
    ]
    return {"id": "carta", "tipo": "carta", "titulo": "Carta conductora", "base": "Borrador para firma del titular",
            "destinatario": nodo.organismo, "parrafos": cuerpo}
